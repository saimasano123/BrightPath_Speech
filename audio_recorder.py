"""
Audio Recorder Module for BrightPath Speech
Handles audio recording functionality with device selection and volume monitoring
"""

import pyaudio
import wave
import numpy as np
import time
from pathlib import Path
from typing import Optional, Dict, List, Tuple


class AudioRecorder:
    """
    Audio recorder with device selection and volume monitoring.
    Optimized for speech recording at 16kHz (Whisper's required sample rate).
    """
    
    def __init__(self, sample_rate: int = 16000, channels: int = 1):
        """
        Initialize the audio recorder.
        
        Args:
            sample_rate: Sample rate in Hz (default 16000 for Whisper)
            channels: Number of audio channels (1 for mono, 2 for stereo)
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk = 1024
        self.format = pyaudio.paInt16
        self.audio = None
        self.stream = None
        
    def list_input_devices(self) -> List[Dict]:
        """
        List all available input devices.
        
        Returns:
            List of dictionaries containing device information
        """
        audio = pyaudio.PyAudio()
        devices = []
        
        try:
            for i in range(audio.get_device_count()):
                device_info = audio.get_device_info_by_index(i)
                if device_info.get('maxInputChannels') > 0:
                    devices.append({
                        'index': i,
                        'name': device_info.get('name'),
                        'channels': device_info.get('maxInputChannels'),
                        'sample_rate': int(device_info.get('defaultSampleRate', 0))
                    })
        finally:
            audio.terminate()
        
        return devices
    
    def get_default_input_device(self) -> int:
        """
        Get the default input device index.
        
        Returns:
            Device index
        """
        audio = pyaudio.PyAudio()
        try:
            device_info = audio.get_default_input_device_info()
            return device_info['index']
        finally:
            audio.terminate()
    
    def find_device_by_name(self, device_name: str) -> Optional[int]:
        """
        Find a device by name (case-insensitive substring match).
        
        Args:
            device_name: Device name or substring to search for
            
        Returns:
            Device index if found, None otherwise
        """
        audio = pyaudio.PyAudio()
        try:
            for i in range(audio.get_device_count()):
                device_info = audio.get_device_info_by_index(i)
                if (device_info.get('maxInputChannels') > 0 and 
                    device_name.lower() in device_info.get('name', '').lower()):
                    return i
        finally:
            audio.terminate()
        
        return None
    
    def check_volume(self, duration: float = 2.0, device_index: Optional[int] = None) -> Dict:
        """
        Perform a volume check to ensure microphone is working.
        
        Args:
            duration: Duration of volume check in seconds
            device_index: Device index (None for default)
            
        Returns:
            Dictionary with volume check results
        """
        if device_index is None:
            device_index = self.get_default_input_device()
        
        audio = pyaudio.PyAudio()
        
        try:
            stream = audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.chunk
            )
            
            print(f"\nVolume check - speak now for {duration} seconds...")
            frames = []
            num_chunks = int(self.sample_rate / self.chunk * duration)
            
            for i in range(num_chunks):
                data = stream.read(self.chunk, exception_on_overflow=False)
                frames.append(data)
                
                # Show real-time volume
                if i % int(self.sample_rate / self.chunk / 2) == 0:  # Update twice per second
                    audio_data = np.frombuffer(data, dtype=np.int16)
                    volume = np.max(np.abs(audio_data))
                    bars = min(int(volume / 500), 50)
                    print(f"Volume: {'|' * bars}", end='\r')
            
            print()  # New line after volume meter
            
            stream.stop_stream()
            stream.close()
            
            # Analyze recorded audio
            audio_data = np.frombuffer(b''.join(frames), dtype=np.int16)
            max_volume = np.max(np.abs(audio_data))
            avg_volume = np.mean(np.abs(audio_data))
            
            # Determine volume quality
            if max_volume < 1000:
                quality = "LOW"
                message = "Volume is too low! Please speak louder or check microphone settings."
            elif max_volume < 5000:
                quality = "MEDIUM"
                message = "Volume is acceptable, but could be louder for best results."
            else:
                quality = "GOOD"
                message = "Volume level is good!"
            
            return {
                'max_volume': int(max_volume),
                'avg_volume': int(avg_volume),
                'quality': quality,
                'message': message,
                'success': True
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Volume check failed: {e}"
            }
        finally:
            audio.terminate()
    
    def record(
        self,
        output_path: str,
        duration: float = 5.0,
        device_index: Optional[int] = None,
        show_volume: bool = True,
        countdown: bool = True
    ) -> Dict:
        """
        Record audio and save to file.
        
        Args:
            output_path: Path to save the audio file
            duration: Recording duration in seconds
            device_index: Input device index (None for default)
            show_volume: Show real-time volume meter during recording
            countdown: Show countdown before recording starts
            
        Returns:
            Dictionary with recording results
        """
        if device_index is None:
            device_index = self.get_default_input_device()
        
        # Create output directory if it doesn't exist
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        audio = pyaudio.PyAudio()
        
        try:
            # Get device info
            device_info = audio.get_device_info_by_index(device_index)
            print(f"\nUsing device: {device_info.get('name')}")
            
            # Countdown
            if countdown:
                print("\nRecording will start in:")
                for i in range(3, 0, -1):
                    print(f"{i}...")
                    time.sleep(1)
            
            # Open stream
            stream = audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.chunk
            )
            
            print(f"\n🎤 Recording for {duration} seconds...")
            print("Speak clearly into your microphone!\n")
            
            frames = []
            num_chunks = int(self.sample_rate / self.chunk * duration)
            
            start_time = time.time()
            
            for i in range(num_chunks):
                data = stream.read(self.chunk, exception_on_overflow=False)
                frames.append(data)
                
                # Show real-time volume
                if show_volume and i % int(self.sample_rate / self.chunk / 4) == 0:
                    audio_data = np.frombuffer(data, dtype=np.int16)
                    volume = np.max(np.abs(audio_data))
                    bars = min(int(volume / 500), 50)
                    elapsed = time.time() - start_time
                    remaining = duration - elapsed
                    print(f"Time: {remaining:.1f}s | Volume: {'|' * bars}".ljust(70), end='\r')
            
            print("\n✓ Recording complete!")
            
            # Stop and close stream
            stream.stop_stream()
            stream.close()
            
            # Calculate audio statistics
            audio_data = np.frombuffer(b''.join(frames), dtype=np.int16)
            max_volume = np.max(np.abs(audio_data))
            avg_volume = np.mean(np.abs(audio_data))
            
            # Save to WAV file
            with wave.open(output_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(audio.get_sample_size(self.format))
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(frames))
            
            print(f"✓ Audio saved to: {output_path}")
            
            return {
                'success': True,
                'file_path': output_path,
                'duration': duration,
                'sample_rate': self.sample_rate,
                'channels': self.channels,
                'max_volume': int(max_volume),
                'avg_volume': int(avg_volume),
                'file_size': Path(output_path).stat().st_size
            }
            
        except Exception as e:
            print(f"\n✗ Recording failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            audio.terminate()
    
    def play_audio(self, audio_path: str) -> Dict:
        """
        Play back an audio file.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with playback results
        """
        if not Path(audio_path).exists():
            return {
                'success': False,
                'error': f"File not found: {audio_path}"
            }
        
        audio = pyaudio.PyAudio()
        
        try:
            # Open WAV file
            wf = wave.open(audio_path, 'rb')
            
            # Get output device
            output_device = audio.get_default_output_device_info()
            print(f"\n🔊 Playing through: {output_device['name']}")
            
            # Open stream
            stream = audio.open(
                format=audio.get_format_from_width(wf.getsampwidth()),
                channels=wf.getnchannels(),
                rate=wf.getframerate(),
                output=True
            )
            
            # Play audio
            chunk = 1024
            data = wf.readframes(chunk)
            
            print("Playing audio...")
            while data:
                stream.write(data)
                data = wf.readframes(chunk)
            
            print("✓ Playback complete!")
            
            # Cleanup
            stream.stop_stream()
            stream.close()
            wf.close()
            
            return {
                'success': True,
                'file_path': audio_path
            }
            
        except Exception as e:
            print(f"✗ Playback failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            audio.terminate()


# Interactive CLI for testing
def interactive_mode():
    """Interactive mode for testing the recorder"""
    print("\n" + "="*60)
    print("BRIGHTPATH SPEECH - AUDIO RECORDER")
    print("="*60)
    
    recorder = AudioRecorder()
    
    # List available devices
    print("\nAvailable input devices:")
    devices = recorder.list_input_devices()
    for i, device in enumerate(devices):
        print(f"{i}. {device['name']} ({device['channels']} channels, {device['sample_rate']} Hz)")
    
    # Select device
    device_index = None
    if len(devices) > 1:
        choice = input(f"\nSelect device (0-{len(devices)-1}, Enter for default): ").strip()
        if choice.isdigit() and 0 <= int(choice) < len(devices):
            device_index = devices[int(choice)]['index']
    
    if device_index is None:
        device_index = recorder.get_default_input_device()
    
    # Volume check
    print("\n" + "="*60)
    print("VOLUME CHECK")
    print("="*60)
    volume_result = recorder.check_volume(duration=2.0, device_index=device_index)
    if volume_result['success']:
        print(f"\n{volume_result['message']}")
        print(f"Max volume: {volume_result['max_volume']}")
        print(f"Avg volume: {volume_result['avg_volume']}")
    
    # Record
    input("\nPress Enter to start recording...")
    
    output_file = f"recording_{int(time.time())}.wav"
    duration = 5.0
    
    result = recorder.record(
        output_path=output_file,
        duration=duration,
        device_index=device_index
    )
    
    if result['success']:
        print(f"\nRecording details:")
        print(f"  File: {result['file_path']}")
        print(f"  Duration: {result['duration']}s")
        print(f"  Sample rate: {result['sample_rate']} Hz")
        print(f"  File size: {result['file_size']} bytes")
        
        # Ask to play back
        playback = input("\nPlay back the recording? [Y/n]: ").strip().lower()
        if playback in ['', 'y', 'yes']:
            recorder.play_audio(output_file)
    
    print("\n" + "="*60)
    print("Done!")
    print("="*60)


if __name__ == "__main__":
    interactive_mode()
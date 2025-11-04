"""
Voice Analyzer Module for BrightPath Speech
Uses Whisper Large-v3 with advanced preprocessing for accurate child speech transcription
"""

import numpy as np
import torch
import soundfile as sf
from scipy import signal
from transformers import WhisperProcessor, WhisperForConditionalGeneration
from pathlib import Path
from typing import Dict, Optional, List


class VoiceAnalyzer:
    """
    Advanced voice analyzer using Whisper Large-v3 with audio preprocessing
    optimized for children's speech patterns.
    """
    
    def __init__(self, model_name: str = "openai/whisper-large-v3", device: Optional[str] = None):
        """
        Initialize the voice analyzer with Whisper Large-v3 model.
        
        Args:
            model_name: Hugging Face model identifier
            device: Device to use ('cuda', 'cpu', or None for auto-detect)
        """
        print("Initializing Voice Analyzer...")
        print("Loading Whisper Large-v3 model (this may take a moment on first run)...")
        
        # Determine device
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        print(f"Using device: {self.device}")
        
        # Load model and processor
        self.processor = WhisperProcessor.from_pretrained(model_name)
        self.model = WhisperForConditionalGeneration.from_pretrained(model_name)
        self.model = self.model.to(self.device)
        
        print("✓ Voice Analyzer ready!")
    
    def apply_noise_reduction(self, audio_input: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Apply noise reduction using high-pass filtering.
        
        Args:
            audio_input: Audio signal as numpy array
            sample_rate: Sample rate in Hz
            
        Returns:
            Filtered audio signal
        """
        try:
            # Apply high-pass filter to remove low-frequency noise
            nyquist = sample_rate / 2
            cutoff = 100  # Hz
            normalized_cutoff = cutoff / nyquist
            b, a = signal.butter(4, normalized_cutoff, btype='high')
            filtered_audio = signal.filtfilt(b, a, audio_input)
            return filtered_audio
        except Exception as e:
            print(f"Warning: Could not apply noise reduction: {e}")
            return audio_input
    
    def enhance_audio(self, audio_input: np.ndarray, sample_rate: int) -> tuple:
        """
        Enhance audio signal for better transcription.
        Applies: mono conversion, resampling, noise reduction, normalization, pre-emphasis.
        
        Args:
            audio_input: Audio signal as numpy array
            sample_rate: Original sample rate
            
        Returns:
            Tuple of (enhanced_audio, sample_rate)
        """
        # Convert to mono if stereo
        if len(audio_input.shape) > 1:
            audio_input = audio_input.mean(axis=1)
        
        # Resample to 16kHz (Whisper's required rate)
        if sample_rate != 16000:
            number_of_samples = round(len(audio_input) * float(16000) / sample_rate)
            audio_input = signal.resample(audio_input, number_of_samples)
            sample_rate = 16000
        
        # Apply noise reduction
        audio_input = self.apply_noise_reduction(audio_input, sample_rate)
        
        # Normalize audio (adjust volume to optimal level)
        max_val = np.max(np.abs(audio_input))
        if max_val > 0:
            audio_input = audio_input / max_val
        
        # Apply pre-emphasis filter to enhance high frequencies
        pre_emphasis = 0.97
        audio_input = np.append(audio_input[0], audio_input[1:] - pre_emphasis * audio_input[:-1])
        
        return audio_input, sample_rate
    
    def clean_transcription(self, text: str) -> str:
        """
        Post-process transcription to remove repetitions and clean up text.
        
        Args:
            text: Raw transcription text
            
        Returns:
            Cleaned text
        """
        # Remove repeated phrases
        parts = text.split('.')
        cleaned_parts = []
        for part in parts:
            part_stripped = part.strip()
            if part_stripped and part_stripped not in cleaned_parts:
                cleaned_parts.append(part_stripped)
        
        cleaned_text = '. '.join(cleaned_parts).strip()
        
        # Remove extra whitespace
        cleaned_text = ' '.join(cleaned_text.split())
        
        return cleaned_text
    
    def transcribe(self, audio_path: str) -> Dict:
        """
        Transcribe audio file using Whisper Large-v3 with advanced preprocessing.
        
        Args:
            audio_path: Path to audio file (WAV format)
            
        Returns:
            Dictionary containing transcription results
        """
        try:
            print(f"Transcribing: {audio_path}")
            
            # Load and enhance audio
            audio_input, samplerate = sf.read(audio_path)
            audio_input, samplerate = self.enhance_audio(audio_input, samplerate)
            
            # Process audio with the processor
            input_features = self.processor(
                audio_input,
                sampling_rate=samplerate,
                return_tensors="pt"
            ).input_features
            input_features = input_features.to(self.device)
            
            # Generate transcription with advanced settings
            with torch.no_grad():
                predicted_ids = self.model.generate(
                    input_features,
                    do_sample=True,
                    num_return_sequences=3,  # Generate multiple candidates
                    language="en",
                    task="transcribe",
                    temperature=0.3,
                    num_beams=5,
                    max_length=448,
                    min_length=1,
                    repetition_penalty=1.5,
                    length_penalty=1.0
                )
            
            # Decode all candidates
            candidates = self.processor.batch_decode(
                predicted_ids,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=True
            )
            
            # Clean and select best candidate (longest non-repetitive)
            cleaned_candidates = [self.clean_transcription(c) for c in candidates]
            best_text = max(cleaned_candidates, key=len)
            
            print(f"✓ Transcription complete: {best_text}")
            
            return {
                'text': best_text,
                'candidates': cleaned_candidates,
                'language': 'en',
                'success': True
            }
            
        except Exception as e:
            print(f"✗ Transcription failed: {e}")
            return {
                'text': '',
                'candidates': [],
                'language': 'en',
                'success': False,
                'error': str(e)
            }
    
    def analyze_pronunciation(self, audio_path: str, target_text: str) -> Dict:
        """
        Analyze pronunciation accuracy against a target text.
        
        Args:
            audio_path: Path to audio file
            target_text: Expected/target text to compare against
            
        Returns:
            Dictionary with pronunciation analysis results
        """
        # Transcribe the audio
        transcription_result = self.transcribe(audio_path)
        
        if not transcription_result['success']:
            return {
                'success': False,
                'error': transcription_result.get('error', 'Transcription failed')
            }
        
        spoken_text = transcription_result['text'].strip().lower()
        target_text_lower = target_text.strip().lower()
        
        # Calculate accuracy metrics
        word_accuracy = self._calculate_word_accuracy(spoken_text, target_text_lower)
        phoneme_accuracy = self._calculate_phoneme_accuracy(spoken_text, target_text_lower)
        
        # Determine if pronunciation is acceptable (80% threshold)
        is_correct = word_accuracy >= 80.0
        
        return {
            'success': True,
            'spoken_text': spoken_text,
            'target_text': target_text,
            'word_accuracy_percentage': round(word_accuracy, 2),
            'phoneme_accuracy_percentage': round(phoneme_accuracy, 2),
            'is_correct': is_correct,
            'transcription_candidates': transcription_result['candidates'],
            'feedback': self._generate_feedback(word_accuracy, spoken_text, target_text_lower)
        }
    
    def _calculate_word_accuracy(self, spoken: str, target: str) -> float:
        """Calculate word-level accuracy using exact matching."""
        spoken_words = spoken.split()
        target_words = target.split()
        
        if not target_words:
            return 0.0
        
        # Count matching words in order
        correct_words = sum(1 for s, t in zip(spoken_words, target_words) if s == t)
        
        # Penalize for extra or missing words
        length_penalty = abs(len(spoken_words) - len(target_words)) / len(target_words)
        accuracy = (correct_words / len(target_words)) * 100
        accuracy = max(0, accuracy - (length_penalty * 20))
        
        return min(accuracy, 100.0)
    
    def _calculate_phoneme_accuracy(self, spoken: str, target: str) -> float:
        """
        Calculate character-level similarity as a proxy for phoneme accuracy.
        Uses Levenshtein-like distance.
        """
        # Simple character-level comparison
        len_target = len(target)
        if len_target == 0:
            return 0.0
        
        # Calculate edit distance
        distance = self._levenshtein_distance(spoken, target)
        accuracy = max(0, (1 - distance / len_target)) * 100
        
        return accuracy
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate Levenshtein distance between two strings."""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def _generate_feedback(self, accuracy: float, spoken: str, target: str) -> str:
        """Generate helpful feedback based on pronunciation accuracy."""
        if accuracy >= 95:
            return "Excellent pronunciation! Perfect accuracy."
        elif accuracy >= 80:
            return "Great job! Your pronunciation is very good."
        elif accuracy >= 60:
            return "Good effort! Keep practicing to improve clarity."
        elif accuracy >= 40:
            return "Nice try! Focus on pronouncing each word clearly."
        else:
            return "Keep practicing! Try saying the words slowly and clearly."
    
    def analyze_speech_metrics(self, text: str) -> Dict:
        """
        Analyze speech for various linguistic metrics.
        
        Args:
            text: Transcribed text to analyze
            
        Returns:
            Dictionary of speech metrics
        """
        if not text:
            return None
        
        words = text.split()
        word_count = len(words)
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        sentence_count = len(sentences)
        avg_words_per_sentence = word_count / max(1, sentence_count)
        
        # Calculate vocabulary diversity
        unique_words = len(set(word.lower() for word in words))
        vocabulary_diversity = unique_words / max(1, word_count)
        
        return {
            "word_count": word_count,
            "sentence_count": sentence_count,
            "avg_words_per_sentence": round(avg_words_per_sentence, 2),
            "unique_words": unique_words,
            "vocabulary_diversity": round(vocabulary_diversity, 3),
            "text_length": len(text)
        }


# Test functionality
if __name__ == "__main__":
    import sys
    
    # Initialize analyzer
    analyzer = VoiceAnalyzer()
    
    # Example usage
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
        
        # Simple transcription
        result = analyzer.transcribe(audio_file)
        print("\n" + "="*50)
        print("TRANSCRIPTION RESULT:")
        print("="*50)
        print(result['text'])
        
        # Speech metrics
        metrics = analyzer.analyze_speech_metrics(result['text'])
        if metrics:
            print("\n" + "="*50)
            print("SPEECH METRICS:")
            print("="*50)
            for key, value in metrics.items():
                print(f"{key.replace('_', ' ').title()}: {value}")
    else:
        print("✓ Voice Analyzer initialized successfully!")
        print("\nUsage: python voice_analyzer.py <audio_file.wav>")
        print("   Or import as module: from voice_analyzer import VoiceAnalyzer")
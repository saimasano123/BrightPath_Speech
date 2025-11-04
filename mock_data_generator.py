"""
Mock Data Generator for BrightPath Speech / TalkMetrics
Generates realistic test data for development and testing
"""

import random
import datetime
from typing import List, Dict, Tuple
import json
from pathlib import Path

class MockDataGenerator:
    def __init__(self):
        # Common speech therapy goals and targets
        self.articulation_targets = {
            'r': ['initial', 'medial', 'final'],
            's': ['initial', 'medial', 'final'],
            'l': ['initial', 'medial', 'final'],
            'th': ['initial', 'medial', 'final'],
            'ch': ['initial', 'medial', 'final']
        }
        
        self.fluency_targets = [
            'easy onset',
            'light contact',
            'prolongation',
            'cancellation',
            'pullout'
        ]
        
        self.language_targets = [
            'present tense verbs',
            'past tense verbs',
            'plurals',
            'pronouns',
            'prepositions',
            'wh-questions',
            'following directions',
            'vocabulary expansion'
        ]

    def generate_student(self) -> Dict:
        """Generate a mock student record"""
        first_names = ['Emma', 'Liam', 'Olivia', 'Noah', 'Ava', 'James', 'Isabella', 'Oliver']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis']
        
        # Generate random date of birth for a student between 5 and 12 years old
        today = datetime.date.today()
        years_ago = random.randint(5, 12)
        dob = today - datetime.timedelta(days=years_ago*365 + random.randint(0, 365))
        
        grade_levels = ['K', '1', '2', '3', '4', '5', '6']
        
        return {
            'first_name': random.choice(first_names),
            'last_name': random.choice(last_names),
            'date_of_birth': dob.isoformat(),
            'grade_level': random.choice(grade_levels),
            'student_id': f"ST{random.randint(10000, 99999)}"
        }

    def generate_iep_goal(self) -> Dict:
        """Generate a realistic IEP goal"""
        goal_types = ['articulation', 'fluency', 'language']
        goal_type = random.choice(goal_types)
        
        if goal_type == 'articulation':
            phoneme = random.choice(list(self.articulation_targets.keys()))
            position = random.choice(self.articulation_targets[phoneme])
            description = f"Student will produce the {phoneme} sound in {position} position of words"
            criteria = f"with {random.randint(80, 90)}% accuracy in {random.randint(3, 5)} consecutive sessions"
        
        elif goal_type == 'fluency':
            strategy = random.choice(self.fluency_targets)
            description = f"Student will use {strategy} technique during conversational speech"
            criteria = f"with {random.randint(80, 90)}% accuracy over {random.randint(3, 5)} consecutive sessions"
        
        else:  # language
            target = random.choice(self.language_targets)
            description = f"Student will correctly use {target} in structured activities"
            criteria = f"with {random.randint(80, 90)}% accuracy across {random.randint(3, 5)} sessions"
        
        start_date = datetime.date.today() - datetime.timedelta(days=random.randint(0, 90))
        
        return {
            'goal_type': goal_type,
            'description': description,
            'target_criteria': criteria,
            'start_date': start_date.isoformat()
        }

    def generate_session_data(self, goal_type: str) -> Dict:
        """Generate mock session data for a given goal type"""
        duration = random.randint(20, 30)  # session duration in minutes
        words_attempted = random.randint(30, 50)
        
        # Simulate gradual improvement over time with some variation
        base_accuracy = random.uniform(0.6, 0.85)
        variation = random.uniform(-0.1, 0.1)
        accuracy = min(1.0, max(0.0, base_accuracy + variation))
        
        words_correct = int(words_attempted * accuracy)
        
        return {
            'duration_minutes': duration,
            'words_attempted': words_attempted,
            'words_correct': words_correct,
            'accuracy_percentage': accuracy * 100,
            'notes': self._generate_session_notes(goal_type, accuracy)
        }

    def _generate_session_notes(self, goal_type: str, accuracy: float) -> str:
        """Generate realistic session notes based on performance"""
        performance_level = 'excellent' if accuracy > 0.9 else 'good' if accuracy > 0.7 else 'fair'
        
        notes_templates = {
            'articulation': [
                f"Student demonstrated {performance_level} production of target sounds.",
                "Used minimal cueing for correct placement.",
                "Practiced in structured activities and conversation.",
            ],
            'fluency': [
                f"Student showed {performance_level} use of fluency techniques.",
                "Demonstrated strategies in structured tasks.",
                "Continued practice needed in spontaneous speech.",
            ],
            'language': [
                f"Student showed {performance_level} understanding of target concepts.",
                "Completed structured activities with varying support.",
                "Will continue to work on generalization.",
            ]
        }
        
        return " ".join(notes_templates.get(goal_type, []))

    def generate_practice_activity(self, goal_type: str) -> Dict:
        """Generate a mock practice activity"""
        difficulty_levels = [1, 2, 3]  # Easy, Medium, Hard
        
        if goal_type == 'articulation':
            phoneme = random.choice(list(self.articulation_targets.keys()))
            words = self._generate_word_list(phoneme)
            activity_type = 'word-practice'
            
        elif goal_type == 'fluency':
            strategy = random.choice(self.fluency_targets)
            words = self._generate_sentence_list()
            activity_type = 'sentence-practice'
            
        else:  # language
            target = random.choice(self.language_targets)
            words = self._generate_language_practice(target)
            activity_type = 'language-activity'
        
        return {
            'activity_type': activity_type,
            'difficulty_level': random.choice(difficulty_levels),
            'content': json.dumps(words)
        }

    def _generate_word_list(self, phoneme: str) -> List[str]:
        """Generate a list of words containing the target phoneme"""
        # This would be replaced with a real word database
        sample_words = {
            'r': ['red', 'train', 'car', 'river', 'door'],
            's': ['sun', 'fast', 'miss', 'sister', 'bus'],
            'l': ['light', 'blue', 'fall', 'yellow', 'ball'],
            'th': ['think', 'math', 'path', 'three', 'bath'],
            'ch': ['chair', 'teach', 'beach', 'church', 'lunch']
        }
        return sample_words.get(phoneme, [])

    def _generate_sentence_list(self) -> List[str]:
        """Generate practice sentences for fluency"""
        return [
            "I like to play outside.",
            "The weather is nice today.",
            "My favorite color is blue.",
            "Can you tell me about your day?",
            "Let's go to the park."
        ]

    def _generate_language_practice(self, target: str) -> List[str]:
        """Generate language practice items"""
        return [
            "The cat ___ on the mat. (is/are)",
            "Yesterday, I ___ to the store. (go/went)",
            "There ___ three books on the table. (is/are)",
            "___ did you go to the park? (Why/What/Where)",
            "Put the pencil ___ the box. (in/on/under)"
        ]

def create_mock_dataset(num_students: int = 5):
    """Create a complete mock dataset"""
    generator = MockDataGenerator()
    dataset = {
        'students': [],
        'goals': [],
        'sessions': [],
        'progress': [],
        'activities': []
    }
    
    # Generate students and their data
    for _ in range(num_students):
        student = generator.generate_student()
        dataset['students'].append(student)
        
        # Generate 2-3 goals per student
        num_goals = random.randint(2, 3)
        for _ in range(num_goals):
            goal = generator.generate_iep_goal()
            dataset['goals'].append({**goal, 'student_id': student['student_id']})
            
            # Generate 8-12 sessions per goal
            num_sessions = random.randint(8, 12)
            for session_num in range(num_sessions):
                session_data = generator.generate_session_data(goal['goal_type'])
                session_date = (datetime.datetime.today() - 
                              datetime.timedelta(days=7*(num_sessions-session_num)))
                
                dataset['sessions'].append({
                    **session_data,
                    'student_id': student['student_id'],
                    'goal_id': len(dataset['goals']),
                    'session_date': session_date.isoformat()
                })
            
            # Generate 3-5 practice activities per goal
            num_activities = random.randint(3, 5)
            for _ in range(num_activities):
                activity = generator.generate_practice_activity(goal['goal_type'])
                dataset['activities'].append({
                    **activity,
                    'goal_id': len(dataset['goals'])
                })
    
    return dataset

if __name__ == "__main__":
    # Generate mock data
    dataset = create_mock_dataset(num_students=5)
    
    # Save to JSON file
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)
    
    with open(output_dir / "mock_data.json", "w") as f:
        json.dump(dataset, f, indent=2)
    
    print("Mock data generated and saved to data/mock_data.json")
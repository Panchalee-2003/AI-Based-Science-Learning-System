"""
Interaction Logger Module
Logs student interactions for analysis and model improvement
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional
from modules.database_manager import DatabaseManager

class InteractionLogger:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.setup_logging()

    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.FileHandler('logs/interaction_logger.log'), logging.StreamHandler()]
        )
        self.logger = logging.getLogger(__name__)

    def log_question_answer(self, student_id: str, grade: str, lesson: str, topic: str,
                          question: str, answer: str, is_correct: bool,
                          time_spent: float = None, difficulty_level: str = 'medium',
                          misconception_detected: bool = False, misconception_type: str = None,
                          feedback: str = None):
        """Log a question-answer interaction"""
        interaction_data = {
            'type': 'question',
            'grade': grade,
            'lesson': lesson,
            'topic': topic,
            'question': question,
            'answer': answer,
            'is_correct': is_correct,
            'time_spent': time_spent,
            'difficulty_level': difficulty_level,
            'misconception_detected': misconception_detected,
            'misconception_type': misconception_type,
            'feedback': feedback
        }

        self.db.log_interaction(student_id, interaction_data)
        self.logger.info(f"Logged question interaction for student {student_id}")

    def log_quiz_attempt(self, student_id: str, grade: str, lesson: str, topic: str,
                        question: str, answer: str, is_correct: bool,
                        time_spent: float = None, hints_used: int = 0,
                        misconception_detected: bool = False, misconception_type: str = None):
        """Log a quiz attempt"""
        interaction_data = {
            'type': 'quiz_answer',
            'grade': grade,
            'lesson': lesson,
            'topic': topic,
            'question': question,
            'answer': answer,
            'is_correct': is_correct,
            'time_spent': time_spent,
            'difficulty_level': 'medium',  # Can be determined by quiz generator
            'misconception_detected': misconception_detected,
            'misconception_type': misconception_type
        }

        self.db.log_interaction(student_id, interaction_data)
        self.logger.info(f"Logged quiz interaction for student {student_id}")

    def log_search_query(self, student_id: str, query: str, grade: str = None, results_count: int = 0):
        """Log a search query"""
        interaction_data = {
            'type': 'search',
            'grade': grade,
            'query': query,
            'results_count': results_count
        }

        self.db.log_interaction(student_id, interaction_data)
        self.logger.info(f"Logged search interaction for student {student_id}")

    def log_note_creation(self, student_id: str, grade: str, lesson: str, topic: str, content_length: int):
        """Log note creation"""
        interaction_data = {
            'type': 'note',
            'grade': grade,
            'lesson': lesson,
            'topic': topic,
            'content_length': content_length
        }

        self.db.log_interaction(student_id, interaction_data)
        self.logger.info(f"Logged note creation for student {student_id}")

    def log_quiz_session(self, student_id: str, quiz_data: Dict[str, Any]):
        """Log a complete quiz session"""
        self.db.log_quiz_session(student_id, quiz_data)
        self.logger.info(f"Logged quiz session for student {student_id}")

    def detect_misconception(self, question: str, answer: str, correct_answer: str) -> Dict[str, Any]:
        """Simple misconception detection based on answer patterns"""
        misconception_types = {
            'gravity_confusion': ['gravity', 'weight', 'mass'],
            'energy_conservation': ['energy', 'conservation', 'law'],
            'chemical_bonds': ['bond', 'ionic', 'covalent'],
            'photosynthesis': ['photosynthesis', 'chlorophyll', 'glucose'],
            'force_motion': ['force', 'motion', 'velocity', 'acceleration'],
            'electricity_circuits': ['current', 'voltage', 'resistance', 'circuit'],
            'heat_temperature': ['heat', 'temperature', 'thermal'],
            'sound_waves': ['sound', 'wave', 'frequency', 'amplitude'],
            'light_reflection': ['light', 'reflection', 'refraction', 'mirror'],
            'matter_states': ['solid', 'liquid', 'gas', 'matter']
        }

        detected = False
        misconception_type = None

        question_lower = question.lower()
        answer_lower = answer.lower()
        correct_lower = correct_answer.lower()

        # Check for common wrong patterns
        for m_type, keywords in misconception_types.items():
            if any(keyword in question_lower for keyword in keywords):
                if self._is_common_wrong_answer(m_type, answer_lower, correct_lower):
                    detected = True
                    misconception_type = m_type
                    break

        return {
            'detected': detected,
            'type': misconception_type,
            'confidence': 0.8 if detected else 0.0  # Simple confidence
        }

    def _is_common_wrong_answer(self, misconception_type: str, answer: str, correct: str) -> bool:
        """Check if answer matches common misconception patterns"""
        wrong_patterns = {
            'gravity_confusion': [
                'gravity is weight', 'gravity depends on mass only',
                'heavier objects fall faster'
            ],
            'energy_conservation': [
                'energy disappears', 'energy is created from nothing',
                'energy can be destroyed'
            ],
            'chemical_bonds': [
                'sharing electrons means losing them', 'ionic bonds share electrons'
            ],
            'photosynthesis': [
                'only happens at night', 'needs darkness', 'produces oxygen only'
            ],
            'force_motion': [
                'force equals velocity', 'motion requires constant force',
                'objects stop moving without force'
            ],
            'electricity_circuits': [
                'current flows from negative to positive', 'resistance decreases current'
            ],
            'heat_temperature': [
                'heat and temperature are the same', 'cold is a substance'
            ],
            'sound_waves': [
                'sound travels faster in solids than gases', 'frequency determines loudness'
            ],
            'light_reflection': [
                'reflection only happens on mirrors', 'light bends in reflection'
            ],
            'matter_states': [
                'particles disappear in gases', 'solids have no particles'
            ]
        }

        patterns = wrong_patterns.get(misconception_type, [])
        return any(pattern in answer for pattern in patterns)

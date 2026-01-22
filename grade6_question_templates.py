"""
Grade 6 Specific Question Templates
Designed for Sri Lankan Grade 6 Science Curriculum
Age-appropriate vocabulary and concepts for 11-12 year old students
"""

from typing import Dict, List, Any

class Grade6QuestionTemplates:
    def __init__(self):
        # Age-appropriate vocabulary and concepts
        self.grade6_vocabulary: Dict[str, List[str]] = {
            # Living World (6.1)
            'living_things': ['organisms', 'living things', 'plants', 'animals', 'microorganisms'],
            'characteristics': ['growth', 'nutrition', 'movement', 'respiration', 'reproduction'],
            'classification': ['plants', 'animals', 'microorganisms'],
            
            # Matter and Energy (6.2)
            'matter_types': ['solid', 'liquid', 'gas'],
            'matter_properties': ['mass', 'volume', 'shape', 'hardness', 'malleability', 'ductility', 'elasticity', 'brittleness', 'texture'],
            'energy_types': ['light', 'heat', 'sound'],
            
            # Basic scientific terms
            'actions': ['observe', 'measure', 'compare', 'classify', 'identify', 'describe'],
            'question_starters': ['What is', 'Which of these', 'How do we know', 'Why does', 'When does']
        }
        
        # Template patterns for Grade 6 level questions
        self.templates: Dict[str, List[str]] = {
            'multiple_choice': [
                "What is the main characteristic of {topic}?",
                "Which of these is an example of {topic}?",
                "How do we identify {topic}?",
                "What happens during {topic}?",
                "Which property does {topic} have?"
            ],
            'true_false': [
                "{statement} - True or False?",
                "It is true that {statement} - True or False?",
                "{fact} is correct - True or False?"
            ],
            'definition': [
                "What is the meaning of '{term}'?",
                "How would you describe '{term}'?",
                "What does '{term}' mean?"
            ],
            'conceptual': [
                "Why is {topic} important?",
                "How do we use {topic} in daily life?",
                "What are the characteristics of {topic}?",
                "How can we identify {topic}?"
            ]
        }
        
        # Activity-based question patterns
        self.activity_templates: List[str] = [
            "What did you observe in the experiment with {materials}?",
            "What conclusion can you draw from the activity about {topic}?",
            "Why did the {observation} happen in the experiment?",
            "What was the purpose of using {material} in the activity?"
        ]

    def get_grade6_question_patterns(self, lesson_topic: str) -> Dict[str, Any]:
        """Get appropriate question patterns for a specific Grade 6 lesson"""
        patterns: Dict[str, Any] = {
            'vocabulary_level': 'simple',
            'complexity': 'basic',
            'age_group': '11-12 years',
            'question_types': ['multiple_choice', 'true_false', 'definition', 'conceptual'],
            'activity_based': True,
            'concrete_examples': True
        }
        return patterns

    def create_grade6_multiple_choice(self, topic: str, content: str, vocabulary_level: str = 'basic') -> List[str]:
        """Create Grade 6 appropriate multiple choice questions"""
        # Simple, direct questions about observable facts
        question_patterns: List[str] = [
            f"What is {topic}?",
            f"Which of these is an example of {topic}?",
            f"How do we know about {topic}?",
            f"What property does {topic} have?"
        ]
        return question_patterns

    def create_grade6_true_false(self, facts: List[str]) -> List[str]:
        """Create Grade 6 appropriate true/false questions"""
        # Focus on basic, observable facts from lessons
        questions: List[str] = []
        for fact in facts:
            if len(fact) < 100:  # Keep it simple for Grade 6
                questions.append(f"True or False: {fact}")
        return questions

    def create_grade6_definitions(self, terms: List[str]) -> List[str]:
        """Create Grade 6 appropriate definition questions"""
        # Simple definitions using Grade 6 vocabulary
        questions: List[str] = []
        for term in terms:
            if term in self.grade6_vocabulary.get('matter_properties', []) or \
               term in self.grade6_vocabulary.get('characteristics', []):
                questions.append(f"What is '{term}'?")
        return questions

    def get_activity_based_questions(self, lesson_content: str) -> List[str]:
        """Generate questions based on textbook activities"""
        questions: List[str] = []
        
        # Look for activity sections in content
        if "Activity" in lesson_content:
            # Extract activity-related content
            activity_lines: List[str] = [line.strip() for line in lesson_content.split('\n') 
                            if "Activity" in line or "You will need" in line or "Method" in line]
            
            for i, line in enumerate(activity_lines):
                if "Activity" in line and i + 1 < len(activity_lines):
                    questions.append(f"What was the purpose of {line}?")
                elif "You will need" in line:
                    questions.append("What materials were used in this activity?")
                elif "Method" in line:
                    questions.append("What steps were followed in this activity?")
        
        return questions

    def is_grade6_appropriate(self, question_text: str) -> bool:
        """Check if a question is appropriate for Grade 6 level"""
        # Simple checks for Grade 6 appropriateness
        complex_indicators: List[str] = [
            'cellular', 'molecular', 'chemical formula', 'photosynthesis detail',
            'complex analysis', 'advanced', 'sophisticated', 'theoretical'
        ]
        
        for indicator in complex_indicators:
            if indicator.lower() in question_text.lower():
                return False
        
        # Check vocabulary complexity
        simple_words: List[str] = ['what', 'which', 'how', 'why', 'when', 'where']
        has_simple_structure = any(word in question_text.lower() for word in simple_words)
        
        return has_simple_structure and len(question_text.split()) <= 15

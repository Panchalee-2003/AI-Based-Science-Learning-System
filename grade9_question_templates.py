"""
Grade 9 Question Templates for Sri Lankan Science Quiz Generator
Specifically designed for Grade 9 students (14-15 years old)
"""

import re
import random
from typing import List, Dict, Any, Optional

class Grade9QuestionTemplates:
    def __init__(self):
        self.grade_level = "Grade 9"
        self.age_group = "14-15 years"
        
        # Grade 9 appropriate question patterns
        self.question_patterns = {
            'definition': [
                "What is the definition of '{term}'?",
                "Which of these best describes '{term}'?",
                "What does '{term}' mean in science?",
                "How would you define '{term}'?",
                "What is meant by '{term}'?"
            ],
            'concept': [
                "What is the main concept behind {topic}?",
                "Which statement about {topic} is correct?",
                "What happens in {topic}?",
                "How does {topic} work?",
                "What is the importance of {topic}?"
            ],
            'process': [
                "What is the process of {topic}?",
                "Which step comes first in {topic}?",
                "How does {topic} occur?",
                "What is required for {topic} to happen?",
                "What is the result of {topic}?"
            ],
            'classification': [
                "Which of these belongs to {category}?",
                "What type of {item} is this?",
                "How can we classify {item}?",
                "Which category does {item} belong to?",
                "What is the characteristic feature of {category}?"
            ],
            'application': [
                "Where is {concept} applied?",
                "What is a real-world application of {concept}?",
                "How is {concept} used in daily life?",
                "In which field is {concept} important?",
                "What would happen without {concept}?"
            ],
            'comparison': [
                "What is the difference between {item1} and {item2}?",
                "How does {item1} compare to {item2}?",
                "Which of these is better for {purpose}: {item1} or {item2}?",
                "What similarity do {item1} and {item2} have?",
                "How are {item1} and {item2} related?"
            ],
            'cause_effect': [
                "What causes {effect}?",
                "What happens when {cause} occurs?",
                "Which of these would result in {effect}?",
                "What is the effect of {cause}?",
                "Why does {effect} happen?"
            ],
            'numerical': [
                "What is the value of {quantity}?",
                "Calculate {expression}?",
                "What is the unit of {quantity}?",
                "How do you measure {quantity}?",
                "What is the formula for {quantity}?"
            ]
        }
        
        # Grade 9 appropriate distractors
        self.distractor_patterns = {
            'microorganisms': ['virus', 'bacteria', 'fungi', 'protozoa'],
            'matter': ['solid', 'liquid', 'gas', 'plasma'],
            'force': ['gravity', 'friction', 'magnetic force', 'electrostatic force'],
            'circulation': ['heart', 'blood vessels', 'blood', 'lymphatic system'],
            'evolution': ['natural selection', 'adaptation', 'mutation', 'speciation'],
            'density': ['mass', 'volume', 'temperature', 'pressure'],
            'waves': ['amplitude', 'frequency', 'wavelength', 'speed'],
            'machines': ['lever', 'pulley', 'wheel and axle', 'inclined plane']
        }

    def is_grade9_appropriate(self, question_text: str) -> bool:
        """Check if a question is appropriate for Grade 9 level"""
        # Age-appropriate vocabulary
        advanced_terms = ['quantum', 'molecular orbital', 'thermodynamics', 'electromagnetic induction']
        simple_terms = ['mommy', 'daddy', 'toy', 'candy']
        
        # Check for too simple or too complex terms
        for term in advanced_terms:
            if term.lower() in question_text.lower():
                return False
        
        for term in simple_terms:
            if term.lower() in question_text.lower():
                return False
        
        return True

    def get_question_by_difficulty(self, content: str, difficulty: str) -> Optional[Dict[str, Any]]:
        """Generate question based on difficulty level"""
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        if not sentences:
            return None
        
        if difficulty == 'easy':
            # Simple factual questions
            simple_sentences = [s for s in sentences if len(s.split()) <= 15]
            if simple_sentences:
                return self._create_simple_question(random.choice(simple_sentences))
        
        elif difficulty == 'medium':
            # Moderate complexity questions
            medium_sentences = [s for s in sentences if 10 < len(s.split()) <= 25]
            if medium_sentences:
                return self._create_medium_question(random.choice(medium_sentences))
        
        elif difficulty == 'hard':
            # Complex conceptual questions
            complex_sentences = [s for s in sentences if len(s.split()) > 15]
            if complex_sentences:
                return self._create_complex_question(random.choice(complex_sentences))
        
        return None

    def _create_simple_question(self, sentence: str) -> Dict[str, Any]:
        """Create a simple Grade 9 question"""
        words = sentence.split()
        if len(words) >= 3:
            # Create "What is..." type questions
            if 'is' in sentence.lower():
                subject = sentence.lower().split('is')[0].strip()
                question = f"What is {subject}?"
                answer = sentence.split('is')[1].strip() if 'is' in sentence else sentence
            else:
                question = f"What is mentioned in: {sentence[:50]}...?"
                answer = sentence
            
            return {
                'question': question,
                'answer': answer,
                'difficulty': 'easy',
                'type': 'factual'
            }
        return None

    def _create_medium_question(self, sentence: str) -> Dict[str, Any]:
        """Create a medium difficulty Grade 9 question"""
        # Create "Which of these..." type questions
        if any(word in sentence.lower() for word in ['type', 'kind', 'category', 'example']):
            question = f"Which of the following is described in the text: {sentence[:60]}...?"
            answer = "Based on the given information"
        else:
            question = f"What does the text say about: {sentence[:50]}...?"
            answer = sentence
        
        return {
            'question': question,
            'answer': answer,
            'difficulty': 'medium',
            'type': 'conceptual'
        }

    def _create_complex_question(self, sentence: str) -> Dict[str, Any]:
        """Create a complex Grade 9 question"""
        # Create "Why" or "How" type questions
        if any(word in sentence.lower() for word in ['because', 'therefore', 'thus', 'hence']):
            question = f"Why is it that {sentence.lower()}?"
            answer = sentence
        elif any(word in sentence.lower() for word in ['process', 'method', 'way', 'mechanism']):
            question = f"How does the process work when {sentence[:50]}...?"
            answer = sentence
        else:
            question = f"Explain why: {sentence[:50]}...?"
            answer = sentence
        
        return {
            'question': question,
            'answer': answer,
            'difficulty': 'hard',
            'type': 'analytical'
        }

    def generate_distractors(self, correct_answer: str, content: str, category: str = None) -> List[str]:
        """Generate appropriate distractors for Grade 9"""
        distractors = []
        
        # Use category-specific distractors if available
        if category and category in self.distractor_patterns:
            distractors = [item for item in self.distractor_patterns[category] 
                          if item.lower() not in correct_answer.lower()][:3]
        
        # Generic distractors if category not found
        if len(distractors) < 3:
            generic_distractors = [
                "None of the above",
                "All of the above", 
                "Cannot be determined from the given information",
                "This is not related to the topic",
                "The information is insufficient"
            ]
            
            for distractor in generic_distractors:
                if distractor not in distractors and len(distractors) < 3:
                    distractors.append(distractor)
        
        return distractors[:3]

    def extract_grade9_vocabulary(self, content: str) -> Dict[str, str]:
        """Extract Grade 9 level vocabulary and definitions"""
        definitions = {}
        
        # Grade 9 appropriate definition patterns
        patterns = [
            r'(\w+)\s+is\s+([^.!?]{20,80})',
            r'(\w+)\s+are\s+([^.!?]{20,80})',
            r'(\w+)\s+means\s+([^.!?]{20,80})',
            r'(\w+)\s+refers\s+to\s+([^.!?]{20,80})',
            r'(\w+)\s+can\s+be\s+defined\s+as\s+([^.!?]{20,80})'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for term, definition in matches:
                term = term.strip()
                definition = definition.strip()
                if len(term) > 3 and len(definition) > 15:
                    definitions[term] = definition
        
        return definitions

    def get_activity_based_questions(self, content: str) -> List[str]:
        """Extract or create activity-based questions suitable for Grade 9"""
        activity_questions = []
        
        # Look for activity indicators in content
        activity_patterns = [
            r'activity\s+\d+[\.\d]*[:\-\s]*(.+)',
            r'do\s+activity[:\-\s]*(.+)',
            r'experiment[:\-\s]*(.+)',
            r'investigate[:\-\s]*(.+)',
            r'observe[:\-\s]*(.+)'
        ]
        
        for pattern in activity_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                question = f"What did you learn from the activity: {match.strip()[:60]}...?"
                activity_questions.append(question)
        
        # If no specific activities found, create generic ones
        if not activity_questions:
            activity_questions = [
                "What observation did you make during the activity?",
                "How did the activity help you understand the concept?",
                "What was the conclusion of the activity?",
                "What did you learn from conducting this activity?",
                "How does this activity relate to real-world applications?"
            ]
        
        return activity_questions[:3]  # Return up to 3 activity questions

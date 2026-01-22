"""
Grade 10 Question Templates for Sri Lankan Science Quiz Generator
Specifically designed for Grade 10 students (15-16 years old)
Advanced concepts with mathematical applications
"""

import re
import random
from typing import List, Dict, Any, Optional

class Grade10QuestionTemplates:
    def __init__(self):
        self.grade_level = "Grade 10"
        self.age_group = "15-16 years"
        
        # Grade 10 appropriate question patterns (more advanced)
        self.question_patterns = {
            'definition': [
                "What is the definition of '{term}' in Grade 10 science?",
                "Which statement best describes '{term}'?",
                "What does '{term}' mean in advanced science?",
                "How would you define '{term}' in this context?",
                "What is the scientific meaning of '{term}'?"
            ],
            'concept': [
                "What is the main concept behind {topic}?",
                "Which statement about {topic} is scientifically accurate?",
                "What happens during {topic}?",
                "How does {topic} work in real applications?",
                "What is the significance of {topic} in science?"
            ],
            'process': [
                "What is the process of {topic}?",
                "Which step comes first in the process of {topic}?",
                "How does {topic} occur in nature?",
                "What is required for {topic} to happen effectively?",
                "What is the result of the {topic} process?"
            ],
            'classification': [
                "Which of these belongs to the category of {category}?",
                "What type of {item} is this according to scientific classification?",
                "How can we classify {item} based on its properties?",
                "Which category does {item} belong to?",
                "What is the characteristic feature that defines {category}?"
            ],
            'application': [
                "Where is {concept} applied in real-world scenarios?",
                "What is a practical application of {concept}?",
                "How is {concept} used in modern technology?",
                "In which scientific field is {concept} important?",
                "What would happen if {concept} was not applied?"
            ],
            'comparison': [
                "What is the difference between {item1} and {item2}?",
                "How does {item1} compare to {item2} in terms of properties?",
                "Which of these is more effective for {purpose}: {item1} or {item2}?",
                "What similarity do {item1} and {item2} share?",
                "How are {item1} and {item2} related in science?"
            ],
            'cause_effect': [
                "What causes {effect} in scientific terms?",
                "What happens when {cause} occurs?",
                "Which of these would result in {effect}?",
                "What is the direct effect of {cause}?",
                "Why does {effect} happen according to scientific principles?"
            ],
            'numerical': [
                "What is the calculated value of {quantity}?",
                "Calculate {expression} using the given formula?",
                "What is the unit of {quantity}?",
                "How do you measure {quantity} accurately?",
                "What is the formula for calculating {quantity}?"
            ],
            'formula': [
                "What is the correct formula for {concept}?",
                "Which equation represents {concept}?",
                "How is {concept} calculated mathematically?",
                "What is the standard formula for {concept}?",
                "Which of these is the proper formula for {concept}?"
            ],
            'analysis': [
                "Analyze the relationship between {concept1} and {concept2}?",
                "What conclusions can be drawn about {topic}?",
                "How do the properties of {topic} affect its function?",
                "What evidence supports the theory of {concept}?",
                "Which factor most significantly influences {topic}?"
            ]
        }
        
        # Grade 10 appropriate distractors (more sophisticated)
        self.distractor_patterns = {
            'chemistry': ['ionic bond', 'covalent bond', 'metallic bond', 'hydrogen bond'],
            'physics': ['velocity', 'acceleration', 'force', 'energy'],
            'biology': ['DNA', 'RNA', 'protein', 'enzyme'],
            'matter': ['solid', 'liquid', 'gas', 'plasma'],
            'forces': ['gravity', 'friction', 'magnetic force', 'electrostatic force'],
            'energy': ['kinetic energy', 'potential energy', 'thermal energy', 'chemical energy'],
            'waves': ['amplitude', 'frequency', 'wavelength', 'speed'],
            'electricity': ['current', 'voltage', 'resistance', 'power']
        }

    def is_grade10_appropriate(self, question_text: str) -> bool:
        """Check if a question is appropriate for Grade 10 level"""
        # Advanced terms appropriate for Grade 10
        advanced_terms = [
            'thermodynamics', 'electromagnetic induction', 'molecular orbital',
            'quantum mechanics', 'stoichiometry', 'genetics', 'inheritance',
            'hydrolysis', 'photosynthesis', 'cellular respiration'
        ]
        # Terms too advanced for Grade 10
        too_advanced_terms = [
            'quantum field theory', 'relativity', 'particle physics',
            'biochemistry pathways', 'molecular dynamics'
        ]
        # Terms too simple for Grade 10
        too_simple_terms = ['mommy', 'daddy', 'toy', 'candy', 'playground']
        
        # Check for too advanced or too simple terms
        for term in too_advanced_terms + too_simple_terms:
            if term.lower() in question_text.lower():
                return False
        
        # Check for appropriate advanced terms
        for term in advanced_terms:
            if term.lower() in question_text.lower():
                return True
        
        return True

    def get_question_by_difficulty(self, content: str, difficulty: str) -> Optional[Dict[str, Any]]:
        """Generate question based on difficulty level for Grade 10"""
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 25]  # Longer sentences for Grade 10
        
        if not sentences:
            return None
        
        if difficulty == 'easy':
            # Simple factual questions for Grade 10
            simple_sentences = [s for s in sentences if len(s.split()) <= 20]
            if simple_sentences:
                return self._create_simple_question(random.choice(simple_sentences))
        
        elif difficulty == 'medium':
            # Moderate complexity questions
            medium_sentences = [s for s in sentences if 15 < len(s.split()) <= 35]
            if medium_sentences:
                return self._create_medium_question(random.choice(medium_sentences))
        
        elif difficulty == 'hard':
            # Complex conceptual and analytical questions
            complex_sentences = [s for s in sentences if len(s.split()) > 25]
            if complex_sentences:
                return self._create_complex_question(random.choice(complex_sentences))
        
        return None

    def _create_simple_question(self, sentence: str) -> Dict[str, Any]:
        """Create a simple Grade 10 question"""
        words = sentence.split()
        if len(words) >= 4:
            # Create "What is..." type questions for Grade 10
            if 'is' in sentence.lower():
                parts = sentence.lower().split('is', 1)
                if len(parts) == 2:
                    subject = parts[0].strip()
                    description = parts[1].strip()
                    question = f"What is {subject}?"
                    answer = description
                else:
                    question = f"What does the text explain about: {subject}?"
                    answer = sentence
            else:
                question = f"According to the lesson, what statement is correct about: {sentence[:60]}...?"
                answer = sentence
            
            return {
                'question': question,
                'answer': answer,
                'difficulty': 'easy',
                'type': 'factual'
            }
        return None

    def _create_medium_question(self, sentence: str) -> Dict[str, Any]:
        """Create a medium difficulty Grade 10 question"""
        # Create analytical questions for Grade 10
        if any(word in sentence.lower() for word in ['type', 'kind', 'category', 'example', 'class']):
            question = f"Which scientific category or type is described in: {sentence[:70]}...?"
            answer = "The content describes a specific scientific category or type"
        elif any(word in sentence.lower() for word in ['process', 'method', 'mechanism', 'function']):
            question = f"What is the main scientific process explained in: {sentence[:60]}...?"
            answer = sentence
        else:
            question = f"What is the key scientific principle discussed in: {sentence[:60]}...?"
            answer = sentence
        
        return {
            'question': question,
            'answer': answer,
            'difficulty': 'medium',
            'type': 'conceptual'
        }

    def _create_complex_question(self, sentence: str) -> Dict[str, Any]:
        """Create a complex Grade 10 question"""
        # Create analytical and evaluative questions for Grade 10
        if any(word in sentence.lower() for word in ['because', 'therefore', 'thus', 'hence', 'consequently']):
            question = f"Why is it scientifically accurate that {sentence.lower()}?"
            answer = sentence
        elif any(word in sentence.lower() for word in ['process', 'method', 'mechanism', 'reaction']):
            question = f"How does this scientific process work when {sentence[:60]}...?"
            answer = sentence
        elif any(word in sentence.lower() for word in ['relationship', 'effect', 'influence', 'impact']):
            question = f"Analyze the relationship described in: {sentence[:60]}...?"
            answer = sentence
        else:
            question = f"Explain the scientific significance of: {sentence[:60]}...?"
            answer = sentence
        
        return {
            'question': question,
            'answer': answer,
            'difficulty': 'hard',
            'type': 'analytical'
        }

    def generate_distractors(self, correct_answer: str, content: str, category: str = None) -> List[str]:
        """Generate appropriate distractors for Grade 10"""
        distractors = []
        
        # Use category-specific distractors if available
        if category and category in self.distractor_patterns:
            distractors = [item for item in self.distractor_patterns[category] 
                          if item.lower() not in correct_answer.lower()][:3]
        
        # Generic distractors if category not found
        if len(distractors) < 3:
            generic_distractors = [
                "This is not supported by scientific evidence",
                "The lesson does not provide this information",
                "This contradicts established scientific principles",
                "This is not relevant to the topic discussed",
                "The available data does not support this conclusion"
            ]
            
            for distractor in generic_distractors:
                if distractor not in distractors and len(distractors) < 3:
                    distractors.append(distractor)
        
        return distractors[:3]

    def extract_grade10_vocabulary(self, content: str) -> Dict[str, str]:
        """Extract Grade 10 level vocabulary and definitions"""
        definitions = {}
        
        # Grade 10 appropriate definition patterns
        patterns = [
            r'(\w+)\s+is\s+([^.!?]{30,100})',
            r'(\w+)\s+are\s+([^.!?]{30,100})',
            r'(\w+)\s+means\s+([^.!?]{30,100})',
            r'(\w+)\s+refers\s+to\s+([^.!?]{30,100})',
            r'(\w+)\s+can\s+be\s+defined\s+as\s+([^.!?]{30,100})',
            r'(\w+)\s+involves\s+([^.!?]{30,100})',
            r'(\w+)\s+consists\s+of\s+([^.!?]{30,100})'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for term, definition in matches:
                term = term.strip()
                definition = definition.strip()
                if len(term) > 4 and len(definition) > 20:
                    definitions[term] = definition
        
        return definitions

    def get_activity_based_questions(self, content: str) -> List[str]:
        """Extract or create activity-based questions suitable for Grade 10"""
        activity_questions = []
        
        # Look for activity indicators in content
        activity_patterns = [
            r'activity\s+\d+[\.\d]*[:\-\s]*(.+)',
            r'do\s+activity[:\-\s]*(.+)',
            r'experiment[:\-\s]*(.+)',
            r'investigate[:\-\s]*(.+)',
            r'observe[:\-\s]*(.+)',
            r'calculate[:\-\s]*(.+)',
            r'analyze[:\-\s]*(.+)',
            r'determine[:\-\s]*(.+)'
        ]
        
        for pattern in activity_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                question = f"What did you learn from the activity: {match.strip()[:70]}...?"
                activity_questions.append(question)
        
        # If no specific activities found, create Grade 10 appropriate ones
        if not activity_questions:
            activity_questions = [
                "What observation did you make during this scientific activity?",
                "How did this experiment help you understand the scientific principle?",
                "What was the conclusion of this laboratory activity?",
                "How does this activity relate to real-world applications?",
                "What scientific skills did you develop through this activity?"
            ]
        
        return activity_questions[:3]  # Return up to 3 activity questions

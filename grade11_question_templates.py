"""
Grade 11 Question Templates for Sri Lankan Science Quiz Generator
Specifically designed for Grade 11 students (16-17 years old)
Research-level concepts with complex mathematical applications
"""

import re
import random
from typing import List, Dict, Any, Optional

class Grade11QuestionTemplates:
    def __init__(self):
        self.grade_level = "Grade 11"
        self.age_group = "16-17 years"
        
        # Grade 11 advanced question patterns (research-level complexity)
        self.question_patterns = {
            'definition': [
                "What is the precise definition of '{term}' in advanced science?",
                "Which statement provides the most accurate description of '{term}'?",
                "How is '{term}' defined in the context of advanced scientific theory?",
                "What is the technical definition of '{term}' according to current research?",
                "How would you precisely define '{term}' in scientific terms?"
            ],
            'concept': [
                "What fundamental principle underlies {topic} in advanced science?",
                "Which statement best explains the complex nature of {topic}?",
                "How does {topic} relate to broader scientific theories?",
                "What is the theoretical framework behind {topic}?",
                "How do advanced concepts of {topic} apply to real-world problems?"
            ],
            'process': [
                "What is the complex mechanism of {topic} at the molecular level?",
                "How does {topic} occur through advanced biochemical processes?",
                "What are the key steps in the {topic} process according to current research?",
                "How does the {topic} mechanism demonstrate advanced scientific principles?",
                "What theoretical models explain the {topic} process?"
            ],
            'classification': [
                "How is {item} classified according to advanced scientific taxonomy?",
                "What criteria are used to classify {item} in modern science?",
                "How do we categorize {item} based on advanced molecular properties?",
                "What is the sophisticated classification system for {item}?",
                "How does the advanced classification of {item} relate to other scientific categories?"
            ],
            'application': [
                "What are the cutting-edge applications of {concept} in modern technology?",
                "How is {concept} applied in advanced engineering systems?",
                "What are the research applications of {concept} in contemporary science?",
                "How does {concept} contribute to technological advancement?",
                "What innovative applications of {concept} are being developed?"
            ],
            'comparison': [
                "How do {item1} and {item2} compare in terms of advanced properties?",
                "What are the fundamental differences between {item1} and {item2}?",
                "How do {item1} and {item2} differ in their molecular structure?",
                "Which of these represents a more advanced form: {item1} or {item2}?",
                "How do the theoretical properties of {item1} compare to {item2}?"
            ],
            'cause_effect': [
                "What are the molecular mechanisms causing {effect}?",
                "How does {cause} result in complex {effect} at the cellular level?",
                "What chain reactions are triggered by {cause}?",
                "How do advanced theories explain {effect} as a result of {cause}?",
                "What are the theoretical consequences of {cause} in advanced systems?"
            ],
            'numerical': [
                "Calculate the advanced value of {quantity} using the given parameters?",
                "What is the precise measurement of {quantity} in advanced units?",
                "How do you determine {quantity} using sophisticated calculation methods?",
                "What is the theoretical value of {quantity} according to current models?",
                "How can {quantity} be measured using advanced experimental techniques?"
            ],
            'formula': [
                "What is the advanced mathematical formula for {concept}?",
                "Which equation best represents the theoretical model of {concept}?",
                "How do you mathematically express {concept} using advanced notation?",
                "What is the precise formula for calculating {concept} in research contexts?",
                "Which of these equations accurately describes {concept} at the molecular level?"
            ],
            'analysis': [
                "Analyze the complex relationship between {concept1} and {concept2}?",
                "What advanced conclusions can be drawn about {topic}?",
                "How do the sophisticated properties of {topic} affect its behavior?",
                "What theoretical evidence supports the advanced model of {concept}?",
                "Which factors most significantly influence the behavior of {topic} at research level?"
            ],
            'synthesis': [
                "How do the concepts of {concept1}, {concept2}, and {concept3} integrate in advanced science?",
                "What comprehensive model emerges from the interaction of {concept1} and {concept2}?",
                "How do these advanced principles create a unified theory of {topic}?",
                "What holistic understanding arises from studying {concept1} and {concept2} together?",
                "How do these advanced concepts form an integrated framework for {topic}?"
            ],
            'evaluation': [
                "Which model best explains the behavior of {topic} in complex systems?",
                "What evidence supports the advanced theory of {concept}?",
                "How do you evaluate the validity of different models for {topic}?",
                "Which theoretical framework provides the most accurate explanation for {concept}?",
                "What criteria are used to assess the reliability of advanced scientific theories?"
            ]
        }
        
        # Grade 11 advanced distractors (research-level sophistication)
        self.distractor_patterns = {
            'semiconductor': ['p-type', 'n-type', 'intrinsic', 'extrinsic', 'doping'],
            'electronics': ['diode', 'transistor', 'amplifier', 'rectifier', 'capacitor'],
            'optics': ['refraction', 'reflection', 'diffraction', 'interference', 'polarization'],
            'chemistry': ['stoichiometry', 'equilibrium', 'kinetics', 'thermodynamics', 'electrochemistry'],
            'physics': ['electromagnetism', 'quantum mechanics', 'thermodynamics', 'relativity', 'wave mechanics'],
            'biology': ['photosynthesis', 'respiration', 'mitosis', 'meiosis', 'genetics'],
            'mathematics': ['calculus', 'differential equations', 'vector analysis', 'matrix theory', 'statistics'],
            'engineering': ['circuit analysis', 'signal processing', 'control systems', 'materials science', 'thermodynamics']
        }

    def is_grade11_appropriate(self, question_text: str) -> bool:
        """Check if a question is appropriate for Grade 11 research level"""
        # Advanced terms appropriate for Grade 11
        advanced_terms = [
            'semiconductor', 'quantum mechanics', 'molecular orbital theory', 'thermodynamics',
            'electrochemistry', 'electromagnetic induction', 'photosynthesis', 'cellular respiration',
            'genetics', 'heredity', 'stoichiometry', 'kinetics', 'equilibrium',
            'wave-particle duality', 'quantum tunneling', 'electromagnetic spectrum',
            'molecular biology', 'biochemistry', 'organic chemistry', 'inorganic chemistry'
        ]
        # Terms too advanced for Grade 11 (university level)
        too_advanced_terms = [
            'quantum chromodynamics', 'general relativity', 'string theory',
            'quantum field theory', 'standard model', 'particle physics',
            'molecular dynamics simulations', 'density functional theory'
        ]
        # Terms too simple for Grade 11
        too_simple_terms = ['mommy', 'daddy', 'toy', 'candy', 'playground', 'basic']
        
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
        """Generate question based on difficulty level for Grade 11"""
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 30]  # Longer, more complex sentences for Grade 11
        
        if not sentences:
            return None
        
        if difficulty == 'easy':
            # Moderate complexity questions for Grade 11 (still advanced)
            simple_sentences = [s for s in sentences if len(s.split()) <= 30]
            if simple_sentences:
                return self._create_grade11_simple_question(random.choice(simple_sentences))
        
        elif difficulty == 'medium':
            # High complexity questions for Grade 11
            medium_sentences = [s for s in sentences if 20 < len(s.split()) <= 50]
            if medium_sentences:
                return self._create_grade11_medium_question(random.choice(medium_sentences))
        
        elif difficulty == 'hard':
            # Research-level complex questions for Grade 11
            complex_sentences = [s for s in sentences if len(s.split()) > 30]
            if complex_sentences:
                return self._create_grade11_complex_question(random.choice(complex_sentences))
        
        return None

    def _create_grade11_simple_question(self, sentence: str) -> Optional[Dict[str, Any]]:
        """Create a simple Grade 11 question (still advanced for the level)"""
        words = sentence.split()
        if len(words) >= 6:
            # Create advanced "What is..." type questions for Grade 11
            if 'is' in sentence.lower():
                parts = sentence.lower().split('is', 1)
                if len(parts) == 2:
                    subject = parts[0].strip()
                    description = parts[1].strip()
                    question = f"What is {subject} in advanced scientific terms?"
                    answer = description
                else:
                    subject = sentence.split()[0] if sentence.split() else "this concept"
                    question = f"What advanced scientific concept does the lesson explain: {subject}?"
                    answer = sentence
            else:
                question = f"What advanced scientific principle is discussed in: {sentence[:80]}...?"
                answer = sentence
            
            return {
                'question': question,
                'answer': answer,
                'difficulty': 'easy',
                'type': 'advanced_factual'
            }
        return None

    def _create_grade11_medium_question(self, sentence: str) -> Dict[str, Any]:
        """Create a medium difficulty Grade 11 question"""
        # Create sophisticated analytical questions for Grade 11
        if any(word in sentence.lower() for word in ['type', 'kind', 'category', 'example', 'class']):
            question = f"Which advanced scientific category or sophisticated type is described in: {sentence[:90]}...?"
            answer = "The content describes a specific advanced scientific category or sophisticated type"
        elif any(word in sentence.lower() for word in ['process', 'method', 'mechanism', 'function']):
            question = f"What is the main advanced scientific process explained in: {sentence[:80]}...?"
            answer = sentence
        elif any(word in sentence.lower() for word in ['formula', 'equation', 'calculation']):
            question = f"How is this advanced scientific formula or equation applied: {sentence[:80]}...?"
            answer = sentence
        else:
            question = f"What is the key advanced scientific principle discussed in: {sentence[:80]}...?"
            answer = sentence
        
        return {
            'question': question,
            'answer': answer,
            'difficulty': 'medium',
            'type': 'sophisticated_conceptual'
        }

    def _create_grade11_complex_question(self, sentence: str) -> Dict[str, Any]:
        """Create a complex Grade 11 question (research-level)"""
        # Create research-level analytical and synthesis questions for Grade 11
        if any(word in sentence.lower() for word in ['because', 'therefore', 'thus', 'hence', 'consequently']):
            question = f"Provide a sophisticated scientific explanation for why {sentence.lower()}"
            answer = sentence
        elif any(word in sentence.lower() for word in ['process', 'method', 'mechanism', 'reaction']):
            question = f"How does this advanced scientific process work at the molecular level when {sentence[:80]}...?"
            answer = sentence
        elif any(word in sentence.lower() for word in ['relationship', 'effect', 'influence', 'impact']):
            question = f"Analyze the complex relationship described in: {sentence[:80]}...?"
            answer = sentence
        elif any(word in sentence.lower() for word in ['theory', 'model', 'principle']):
            question = f"How does this advanced theory or model contribute to our understanding of: {sentence[:80]}...?"
            answer = sentence
        else:
            question = f"Explain the significance of this advanced scientific concept: {sentence[:80]}...?"
            answer = sentence
        
        return {
            'question': question,
            'answer': answer,
            'difficulty': 'hard',
            'type': 'research_level_analytical'
        }

    def generate_distractors(self, correct_answer: str, content: str, category: str = None) -> List[str]:
        """Generate advanced distractors for Grade 11"""
        distractors = []
        
        # Use category-specific distractors if available
        if category and category in self.distractor_patterns:
            distractors = [item for item in self.distractor_patterns[category] 
                          if item.lower() not in correct_answer.lower()][:3]
        
        # Advanced generic distractors if category not found
        if len(distractors) < 3:
            generic_distractors = [
                "This is not supported by current scientific research",
                "The advanced lesson does not provide this theoretical framework",
                "This contradicts established principles of advanced science",
                "This is not relevant to the sophisticated scientific topic discussed",
                "The available experimental data does not support this advanced conclusion",
                "This represents an outdated scientific model not used in current research"
            ]
            
            for distractor in generic_distractors:
                if distractor not in distractors and len(distractors) < 3:
                    distractors.append(distractor)
        
        return distractors[:3]

    def extract_grade11_vocabulary(self, content: str) -> Dict[str, str]:
        """Extract Grade 11 level advanced vocabulary and definitions"""
        definitions = {}
        
        # Grade 11 advanced definition patterns
        patterns = [
            r'(\w+)\s+is\s+([^.!?]{40,120})',
            r'(\w+)\s+are\s+([^.!?]{40,120})',
            r'(\w+)\s+means\s+([^.!?]{40,120})',
            r'(\w+)\s+refers\s+to\s+([^.!?]{40,120})',
            r'(\w+)\s+can\s+be\s+defined\s+as\s+([^.!?]{40,120})',
            r'(\w+)\s+involves\s+([^.!?]{40,120})',
            r'(\w+)\s+consists\s+of\s+([^.!?]{40,120})',
            r'(\w+)\s+is\s+characterized\s+by\s+([^.!?]{40,120})',
            r'(\w+)\s+demonstrates\s+([^.!?]{40,120})'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for term, definition in matches:
                term = term.strip()
                definition = definition.strip()
                if len(term) > 5 and len(definition) > 30:
                    definitions[term] = definition
        
        return definitions

    def get_research_based_questions(self, content: str) -> List[str]:
        """Extract or create research-based questions suitable for Grade 11"""
        research_questions = []
        
        # Look for research indicators in content
        research_patterns = [
            r'research[:\-\s]*(.+)',
            r'study[:\-\s]*(.+)',
            r'investigation[:\-\s]*(.+)',
            r'experiment[:\-\s]*(.+)',
            r'analysis[:\-\s]*(.+)',
            r'model[:\-\s]*(.+)',
            r'theory[:\-\s]*(.+)',
            r'principle[:\-\s]*(.+)'
        ]
        
        for pattern in research_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                question = f"What does the research reveal about: {match.strip()[:80]}...?"
                research_questions.append(question)
        
        # If no specific research found, create advanced ones
        if not research_questions:
            research_questions = [
                "What does current research tell us about this advanced scientific concept?",
                "How do modern theories explain this sophisticated scientific phenomenon?",
                "What experimental evidence supports this advanced scientific principle?",
                "How does this research contribute to our understanding of complex systems?",
                "What are the implications of this advanced scientific discovery?"
            ]
        
        return research_questions[:3]  # Return up to 3 research questions

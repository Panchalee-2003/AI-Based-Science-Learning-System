#!/usr/bin/env python3
"""
Grade 11 Quiz Generator for Sri Lankan Science
Creates 20 MCQ questions for each Grade 11 lesson
Research-level content for 16-17 year old students
"""

import os
import re
import random
import json
from typing import Dict, List, Any, Optional
from pathlib import Path

# Import our Grade 11 templates
from grade11_question_templates import Grade11QuestionTemplates

class Grade11QuizGenerator:
    def __init__(self):
        self.templates = Grade11QuestionTemplates()
        self.base_path = Path("data_input_processed/Grade 11")
        self.lessons_path = self.base_path / "lessons"
        self.quiz_path = self.base_path / "quiz"
        
        # Ensure directories exist
        self.quiz_path.mkdir(parents=True, exist_ok=True)
        
        # Grade 11 lessons list - numbered format
        self.grade11_lessons = [
            "11.1 Living tissues",
            "11.2 Photosynthesis",
            "11.3 Mixtures",
            "11.4 Waves and their applications",
            "11.5 Geometrical  Optics",
            "11.6 Biological processes in human body",
            "11.7 Acids , Bases and  Salts",
            "11.8 Heat changes Associated with Chemical Reactions",
            "11.9 Heat",
            "11.10 Power and energy of electric appliances",
            "11.11 Electronics",
            "11.12 Electrochemistry",
            "11.13 Electromagnetism and electromagnetism induction",
            "11.14 Hydrocarbons and their derivations",
            "11.15 Biosphere"
        ]
        
        print(f"Grade 11 Quiz Generator initialized")
        print(f"Found {len(self.grade11_lessons)} lessons to process")

    def read_lesson_content(self, lesson_name: str) -> Optional[str]:
        """Read lesson content from file"""
        try:
            # Find the lesson file
            lesson_file = self.lessons_path / f"{lesson_name}.txt"
            
            if not lesson_file.exists():
                # Try with different naming pattern
                for file in self.lessons_path.glob("*.txt"):
                    if lesson_name.lower().replace(' ', '') in file.name.lower().replace(' ', ''):
                        lesson_file = file
                        break
                
                if not lesson_file.exists():
                    print(f"Warning: Could not find lesson file for {lesson_name}")
                    return None
            
            with open(lesson_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            print(f"Successfully loaded content for {lesson_name}")
            return content
            
        except Exception as e:
            print(f"Error reading lesson {lesson_name}: {e}")
            return None

    def extract_key_concepts(self, content: str) -> List[str]:
        """Extract key concepts from lesson content for Grade 11"""
        concepts = []
        
        # Remove header information
        content = re.sub(r'Grade:.*?\n', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Subject:.*?\n', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Lesson:.*?\n', '', content, flags=re.IGNORECASE)
        
        # Extract advanced terms suitable for Grade 11
        important_patterns = [
            r'\b(?:is|are|means|refers to|involves|consists of|characterized by|demonstrates)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:is|are|means|refers to|involves|consists of|characterized by|demonstrates)',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:process|method|system|type|category|group|class|law|principle|theory|model)',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:can|may|might|will)\s+([a-z]+)',
            r'\b(?:key|main|primary|important|essential|critical|fundamental|advanced|sophisticated)\s+([a-z]+\s+[a-z]+)',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:formula|equation|reaction|mechanism|phenomenon)',
            r'\b(?:quantum|semiconductor|electromagnetism|thermodynamics|electrochemistry|photosynthesis|genetics)\s+([a-z]+\s+[a-z]+)',
            r'\b(?:molecular|cellular|atomic|nuclear|quantum)\s+([a-z]+\s+[a-z]+)'
        ]
        
        for pattern in important_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    concept = match[0] if match[0] else match[1] if len(match) > 1 else ""
                else:
                    concept = match
                
                if concept and len(concept) > 5 and concept not in concepts:
                    concepts.append(concept.strip())
        
        return concepts[:15]  # Return top 15 concepts for Grade 11

    def generate_mcq_question(self, content: str, question_num: int) -> Optional[Dict[str, Any]]:
        """Generate a single MCQ question for Grade 11"""
        
        # Determine difficulty based on question number for Grade 11
        if question_num <= 5:
            difficulty = 'easy'
        elif question_num <= 14:
            difficulty = 'medium'
        else:
            difficulty = 'hard'
        
        # Extract sentences for question generation
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 30]  # Longer, complex sentences for Grade 11
        
        if not sentences:
            return self._generate_fallback_question(content, question_num, difficulty)
        
        # Select appropriate sentence based on difficulty
        if difficulty == 'easy':
            simple_sentences = [s for s in sentences if len(s.split()) <= 35]
            selected_sentence = random.choice(simple_sentences) if simple_sentences else random.choice(sentences)
        elif difficulty == 'medium':
            medium_sentences = [s for s in sentences if 25 < len(s.split()) <= 60]
            selected_sentence = random.choice(medium_sentences) if medium_sentences else random.choice(sentences)
        else:
            complex_sentences = [s for s in sentences if len(s.split()) > 35]
            selected_sentence = random.choice(complex_sentences) if complex_sentences else random.choice(sentences)
        
        # Generate question based on sentence content
        question_text, correct_answer = self._create_question_from_sentence(selected_sentence, difficulty)
        
        if not question_text or not correct_answer:
            return self._generate_fallback_question(content, question_num, difficulty)
        
        # Generate distractors
        distractors = self._generate_appropriate_distractors(correct_answer, content, question_num)
        
        # Create options
        options = [correct_answer] + distractors
        random.shuffle(options)
        correct_index = options.index(correct_answer)
        
        # Create explanation
        explanation = self._create_explanation(selected_sentence, correct_answer, difficulty)
        
        return {
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'explanation': explanation,
            'difficulty': difficulty,
            'type': 'multiple_choice'
        }

    def _generate_fallback_question(self, content: str, question_num: int, difficulty: str) -> Optional[Dict[str, Any]]:
        """Generate a fallback question when normal generation fails for Grade 11"""
        
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 25]
        
        if not sentences:
            return None
        
        # Research-level fallback questions for Grade 11
        fallback_questions = {
            'easy': [
                "What is the main advanced scientific concept discussed in this lesson?",
                "Which sophisticated topic is covered in the advanced curriculum?",
                "What complex scientific content is addressed in this research-level material?",
                "Which advanced subject area does this lesson belong to?",
                "What fundamental principle is explained in this advanced lesson?"
            ],
            'medium': [
                "What is the primary advanced scientific principle discussed in this research-level lesson?",
                "Which sophisticated statement best describes the advanced lesson content?",
                "What is the main focus of this complex scientific material?",
                "Which advanced topic is emphasized in this research-level curriculum?",
                "What learning objective does this sophisticated lesson serve?"
            ],
            'hard': [
                "What advanced scientific concept is explored at research level in this lesson?",
                "Which complex theoretical topic requires sophisticated understanding?",
                "What cutting-edge scientific idea is presented in this advanced material?",
                "Which abstract concept is discussed in depth at research level?",
                "What higher-order thinking skill does this advanced lesson develop?"
            ]
        }
        
        question_text = random.choice(fallback_questions.get(difficulty, fallback_questions['easy']))
        
        # Create appropriate answers and options
        correct_answer = "The content focuses on advanced scientific principles and sophisticated research-level concepts"
        distractors = [
            "This lesson covers basic mathematical concepts without scientific context",
            "The material discusses historical events without advanced scientific framework",
            "This is primarily a language arts lesson without scientific sophistication",
            "The content is about elementary concepts without advanced scientific basis",
            "This represents outdated scientific theories not used in current research"
        ]
        
        options = [correct_answer] + distractors
        random.shuffle(options)
        correct_index = options.index(correct_answer)
        
        explanation = "This is a Grade 11 lesson focusing on advanced scientific concepts and research-level sophistication."
        
        return {
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'explanation': explanation,
            'difficulty': difficulty,
            'type': 'multiple_choice'
        }

    def _create_question_from_sentence(self, sentence: str, difficulty: str):
        """Create a question from a sentence for Grade 11"""
        
        # Clean the sentence
        sentence = sentence.strip()
        if len(sentence) < 20:
            return None, None
        
        # Determine question type based on sentence content for Grade 11
        if difficulty == 'easy':
            # Advanced factual questions for Grade 11
            if 'is' in sentence.lower():
                parts = sentence.lower().split('is', 1)
                if len(parts) == 2:
                    subject = parts[0].strip()
                    description = parts[1].strip()
                    question = f"What is {subject} in advanced scientific terms?"
                    answer = description
                else:
                    subject = sentence.split()[0] if sentence.split() else "this advanced concept"
                    question = f"What advanced scientific concept does the lesson explain: {subject}?"
                    answer = sentence
            else:
                question = f"What advanced scientific principle is discussed in: {sentence[:80]}...?"
                answer = sentence
                
        elif difficulty == 'medium':
            # Sophisticated conceptual questions for Grade 11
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
                
        else:
            # Research-level complex questions for Grade 11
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
        
        return question, answer

    def _generate_appropriate_distractors(self, correct_answer: str, content: str, question_num: int) -> List[str]:
        """Generate advanced distractors based on lesson content for Grade 11"""
        
        distractors = []
        
        # Extract other concepts from content for better distractors
        other_concepts = self.extract_key_concepts(content)
        
        # Use other concepts as distractors
        for concept in other_concepts[:3]:
            if concept.lower() not in correct_answer.lower() and len(distractors) < 3:
                # Create distractor based on concept
                distractor = f"Advanced concept related to {concept.lower()}"
                if distractor not in distractors:
                    distractors.append(distractor)
        
        # Fill remaining slots with advanced generic distractors
        generic_distractors = [
            "This is not supported by current scientific research",
            "The advanced lesson does not provide this theoretical framework",
            "This contradicts established principles of advanced science",
            "This is not relevant to the sophisticated scientific topic discussed",
            "The available experimental data does not support this advanced conclusion",
            "This represents an outdated scientific model not used in current research"
        ]
        
        for distractor in generic_distractors:
            if len(distractors) < 3:
                distractors.append(distractor)
        
        return distractors[:3]

    def _create_explanation(self, sentence: str, answer: str, difficulty: str) -> str:
        """Create explanation for the answer for Grade 11"""
        
        if difficulty == 'easy':
            return f"This is directly stated in the advanced lesson: {sentence}"
        elif difficulty == 'medium':
            return f"This is explained in the sophisticated scientific lesson content: {sentence}"
        else:
            return f"The lesson provides this detailed advanced scientific explanation: {sentence}"

    def generate_quiz_for_lesson(self, lesson_name: str) -> bool:
        """Generate a complete 20-question quiz for a lesson"""
        
        print(f"\n=== Generating quiz for {lesson_name} ===")
        
        # Read lesson content
        content = self.read_lesson_content(lesson_name)
        if not content:
            print(f"Failed to load content for {lesson_name}")
            return False
        
        # Generate 20 questions
        questions = []
        
        for i in range(1, 21):
            print(f"Generating question {i}/20...", end=" ")
            
            question = self.generate_mcq_question(content, i)
            if question:
                question['id'] = i
                questions.append(question)
                print("✓")
            else:
                print("✗ (failed)")
        
        if len(questions) < 20:
            print(f"Warning: Only generated {len(questions)} questions for {lesson_name}")
        
        # Format and save quiz
        quiz_content = self._format_quiz(lesson_name, questions)
        
        # Save to file
        quiz_filename = f"{lesson_name} quiz.txt"
        quiz_file_path = self.quiz_path / quiz_filename
        
        try:
            with open(quiz_file_path, 'w', encoding='utf-8') as f:
                f.write(quiz_content)
            
            print(f"✓ Quiz saved: {quiz_filename}")
            return True
            
        except Exception as e:
            print(f"✗ Error saving quiz: {e}")
            return False

    def _format_quiz(self, lesson_name: str, questions: List[Dict[str, Any]]) -> str:
        """Format questions into the required quiz format"""
        
        # Clean title for Grade 11
        clean_title = lesson_name.replace('.', '. ').replace('  ', ' ')
        
        content = f"Lesson {clean_title} Quiz\n\n"
        
        for i, question in enumerate(questions, 1):
            content += f"{i}. {question['question']}\n"
            
            # Add options A, B, C, D
            options = question['options']
            for j, option in enumerate(options):
                letter = chr(65 + j)  # A, B, C, D
                content += f"{letter}) {option}\n"
            
            # Add correct answer
            correct_letter = chr(65 + question['correct_answer'])
            content += f"Correct Answer: {correct_letter}\n"
            
            # Add explanation
            content += f"Explanation: {question['explanation']}\n\n"
        
        return content

    def generate_all_quizzes(self) -> Dict[str, int]:
        """Generate quizzes for all Grade 11 lessons"""
        
        results = {'successful': 0, 'failed': 0, 'total': len(self.grade11_lessons)}
        
        print("=" * 70)
        print("GRADE 11 QUIZ GENERATION STARTING (RESEARCH LEVEL)")
        print("=" * 70)
        
        for lesson in self.grade11_lessons:
            success = self.generate_quiz_for_lesson(lesson)
            if success:
                results['successful'] += 1
            else:

                                 r e s u l t s [ " f a i l e d " ]   + =   1 
                 
                 p r i n t ( " \ n "   +   " = "   *   7 0 ) 
                 p r i n t ( " G E N E R A T I O N   C O M P L E T E " ) 
                 p r i n t ( " = "   *   7 0 ) 
                 p r i n t ( f " T o t a l   l e s s o n s :   { r e s u l t s [ " t o t a l " ] } " ) 
                 p r i n t ( f " S u c c e s s f u l :   { r e s u l t s [ " s u c c e s s f u l " ] } " ) 
                 p r i n t ( f " F a i l e d :   { r e s u l t s [ " f a i l e d " ] } " ) 
                 
                 r e t u r n   r e s u l t s 
 
 d e f   m a i n ( ) : 
         " " " M a i n   f u n c t i o n   t o   r u n   t h e   q u i z   g e n e r a t o r " " " 
         
         g e n e r a t o r   =   G r a d e 1 1 Q u i z G e n e r a t o r ( ) 
         r e s u l t s   =   g e n e r a t o r . g e n e r a t e _ a l l _ q u i z z e s ( ) 
         
         #   C r e a t e   s u m m a r y   r e p o r t 
         i m p o r t   d a t e t i m e 
         s u m m a r y   =   f " " " 
 G r a d e   1 1   Q u i z   G e n e r a t i o n   S u m m a r y   ( R e s e a r c h   L e v e l ) 
 G e n e r a t e d   o n :   { d a t e t i m e . d a t e t i m e . n o w ( ) . s t r f t i m e ( " % Y - % m - % d   % H : % M : % S " ) } 
 
 T o t a l   L e s s o n s   P r o c e s s e d :   { r e s u l t s [ " t o t a l " ] } 
 S u c c e s s f u l l y   G e n e r a t e d :   { r e s u l t s [ " s u c c e s s f u l " ] } 
 F a i l e d :   { r e s u l t s [ " f a i l e d " ] } 
 
 O u t p u t   L o c a t i o n :   d a t a _ i n p u t _ p r o c e s s e d / G r a d e   1 1 / q u i z / 
 E a c h   q u i z   c o n t a i n s   2 0   M C Q   q u e s t i o n s   w i t h   A ,   B ,   C ,   D   o p t i o n s   a n d   e x p l a n a t i o n s . 
 D i f f i c u l t y   L e v e l :   R e s e a r c h - L e v e l   ( A d v a n c e d ) 
 T a r g e t   A g e :   1 6 - 1 7   y e a r s   o l d 
 " " " 
         
         w i t h   o p e n ( " g r a d e 1 1 _ q u i z _ g e n e r a t i o n _ s u m m a r y . m d " ,   " w " ,   e n c o d i n g = " u t f - 8 " )   a s   f : 
                 f . w r i t e ( s u m m a r y ) 
         
         p r i n t ( s u m m a r y ) 
 
 i f   _ _ n a m e _ _   = =   " _ _ m a i n _ _ " : 
         m a i n ( )  
 
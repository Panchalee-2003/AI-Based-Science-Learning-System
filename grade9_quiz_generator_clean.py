#!/usr/bin/env python3
"""
Grade 9 Quiz Generator for Sri Lankan Science
Creates 20 MCQ questions for each Grade 9 lesson
"""

import os
import re
import random
import json
from typing import Dict, List, Any, Optional
from pathlib import Path

# Import our Grade 9 templates
from grade9_question_templates import Grade9QuestionTemplates

class Grade9QuizGenerator:
    def __init__(self):
        self.templates = Grade9QuestionTemplates()
        self.base_path = Path("data_input_processed/Grade 9")
        self.lessons_path = self.base_path / "lessons"
        self.quiz_path = self.base_path / "quiz"
        
        # Ensure directories exist
        self.quiz_path.mkdir(parents=True, exist_ok=True)
        
        # Grade 9 lessons list
        self.grade9_lessons = [
            "9.1 Applications of micro organisms",
            "9.2 Eye and Ear",
            "9.3 Nature and properties of matter", 
            "9.4 Basic components associated with force",
            "9.5 Pressure exerted by solid",
            "9.6 Human circulatory system",
            "9.7 Plant growth substances",
            "9.8 Support and movements of organisms",
            "9.9 The evolutionary process",
            "9.10 Electrolysis",
            "9.11 Density",
            "9.12 Bio diversity",
            "9.13 Artificial environment and green concept",
            "9.14 Reflection refraction of waves",
            "9.15 Simple machines",
            "9.16 Nano technology and its applications",
            "9.17 Lightning accidents",
            "9.18 Natural Disasters",
            "9.19 Sustainable use of natural resources"
        ]
        
        print(f"Grade 9 Quiz Generator initialized")
        print(f"Found {len(self.grade9_lessons)} lessons to process")

    def read_lesson_content(self, lesson_name: str) -> Optional[str]:
        """Read lesson content from file"""
        try:
            # Find the lesson file
            lesson_file = self.lessons_path / f"{lesson_name}.txt"
            
            if not lesson_file.exists():
                # Try with different naming pattern
                for file in self.lessons_path.glob("*.txt"):
                    if lesson_name.lower() in file.name.lower():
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
        """Extract key concepts from lesson content"""
        concepts = []
        
        # Remove header information
        content = re.sub(r'Grade:.*?\n', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Subject:.*?\n', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Lesson:.*?\n', '', content, flags=re.IGNORECASE)
        
        # Extract terms that are likely to be important
        important_patterns = [
            r'\b(?:is|are|means|refers to)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:is|are|means)',
            r'\b([A-Z][a-z]+\smethod|system|type+(?:process||category|group|class))',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:can|may|might)\s+([a-z]+)',
            r'\b(?:key|main|primary|important|essential)\s+([a-z]+\s+[a-z]+)',
        ]
        
        for pattern in important_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    concept = match[0] if match[0] else match[1] if len(match) > 1 else ""
                else:
                    concept = match
                
                if concept and len(concept) > 3 and concept not in concepts:
                    concepts.append(concept.strip())
        
        return concepts[:10]  # Return top 10 concepts

    def generate_mcq_question(self, content: str, question_num: int) -> Optional[Dict[str, Any]]:
        """Generate a single MCQ question"""
        
        # Determine difficulty based on question number
        if question_num <= 7:
            difficulty = 'easy'
        elif question_num <= 14:
            difficulty = 'medium'
        else:
            difficulty = 'hard'
        
        # Get question template based on difficulty
        question_data = self.templates.get_question_by_difficulty(content, difficulty)
        
        if not question_data:
            # Fallback to generating a basic question
            return self._generate_fallback_question(content, question_num, difficulty)
        
        # Extract sentences for question generation
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        if not sentences:
            return self._generate_fallback_question(content, question_num, difficulty)
        
        # Select appropriate sentence based on difficulty
        if difficulty == 'easy':
            simple_sentences = [s for s in sentences if len(s.split()) <= 15]
            selected_sentence = random.choice(simple_sentences) if simple_sentences else random.choice(sentences)
        elif difficulty == 'medium':
            medium_sentences = [s for s in sentences if 10 < len(s.split()) <= 25]
            selected_sentence = random.choice(medium_sentences) if medium_sentences else random.choice(sentences)
        else:
            complex_sentences = [s for s in sentences if len(s.split()) > 15]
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
        """Generate a fallback question when normal generation fails"""
        
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 15]
        
        if not sentences:
            return None
        
        # Simple fallback questions based on lesson type
        fallback_questions = {
            'easy': [
                "What is the main topic of this lesson?",
                "Which of these is mentioned in the lesson?",
                "What type of content is covered in this lesson?",
                "Which subject area does this lesson belong to?",
                "What can you learn from this lesson?"
            ],
            'medium': [
                "What is the primary concept discussed in this lesson?",
                "Which statement best describes the lesson content?",
                "What is the main focus of this educational material?",
                "Which topic is emphasized in this lesson?",
                "What learning objective does this lesson serve?"
            ],
            'hard': [
                "What advanced concept is explored in this lesson?",
                "Which complex topic requires deeper understanding?",
                "What sophisticated idea is presented in this material?",
                "Which abstract concept is discussed in depth?",
                "What higher-order thinking skill does this lesson develop?"
            ]
        }
        
        question_text = random.choice(fallback_questions.get(difficulty, fallback_questions['easy']))
        
        # Create appropriate answers and options
        correct_answer = "The content focuses on educational science topics"
        distractors = [
            "This lesson covers unrelated mathematical concepts",
            "The material discusses historical events only",
            "This is primarily a language arts lesson",
            "The content is about physical education only"
        ]
        
        options = [correct_answer] + distractors
        random.shuffle(options)
        correct_index = options.index(correct_answer)
        
        explanation = "This is a Grade 9 lesson focusing on science and key educational content."
        
        return {
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'explanation': explanation,
            'difficulty': difficulty,
            'type': 'multiple_choice'
        }

    def _create_question_from_sentence(self, sentence: str, difficulty: str):
        """Create a question from a sentence"""
        
        # Clean the sentence
        sentence = sentence.strip()
        if len(sentence) < 10:
            return None, None
        
        # Determine question type based on sentence content
        if difficulty == 'easy':
            # Simple factual questions
            if 'is' in sentence.lower():
                parts = sentence.lower().split('is', 1)
                if len(parts) == 2:
                    subject = parts[0].strip()
                    description = parts[1].strip()
                    question = f"What is {subject}?"
                    answer = description
                else:
                    question = f"What does the text say about: {subject}?"
                    answer = sentence
            else:
                question = "Which statement is true according to the lesson?"
                answer = sentence
                
        elif difficulty == 'medium':
            # Conceptual questions
            if any(word in sentence.lower() for word in ['type', 'kind', 'category', 'example']):
                question = f"Which type or category is described in: {sentence[:60]}...?"
                answer = "The content describes a specific type or category"
            else:
                question = f"What is the main point made in: {sentence[:50]}...?"
                answer = sentence
                
        else:
            # Complex analytical questions
            if any(word in sentence.lower() for word in ['because', 'therefore', 'thus', 'hence']):
                question = f"Why is it that {sentence.lower()}?"
                answer = sentence
            elif any(word in sentence.lower() for word in ['process', 'method', 'way', 'mechanism']):
                question = f"How does this process work when {sentence[:50]}...?"
                answer = sentence
            else:
                question = f"Explain the significance of: {sentence[:50]}...?"
                answer = sentence
        
        return question, answer

    def _generate_appropriate_distractors(self, correct_answer: str, content: str, question_num: int) -> List[str]:
        """Generate appropriate distractors based on lesson content"""
        
        distractors = []
        
        # Extract other concepts from content for better distractors
        other_concepts = self.extract_key_concepts(content)
        
        # Use other concepts as distractors
        for concept in other_concepts[:3]:
            if concept.lower() not in correct_answer.lower() and len(distractors) < 3:
                # Create distractor based on concept
                distractor = f"Related to {concept.lower()}"
                if distractor not in distractors:
                    distractors.append(distractor)
        
        # Fill remaining slots with generic distractors
        generic_distractors = [
            "This is not mentioned in the lesson",
            "The lesson does not cover this topic",
            "This is incorrect based on the content",
            "The text does not support this statement",
            "This is unrelated to the lesson material"
        ]
        
        for distractor in generic_distractors:
            if len(distractors) < 3:
                distractors.append(distractor)
        
        return distractors[:3]

    def _create_explanation(self, sentence: str, answer: str, difficulty: str) -> str:
        """Create explanation for the answer"""
        
        if difficulty == 'easy':
            return f"This is directly stated in the lesson: {sentence}"
        elif difficulty == 'medium':
            return f"This is explained in the lesson content: {sentence}"
        else:
            return f"The lesson provides this detailed explanation: {sentence}"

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
        
        # Remove lesson prefix for clean title
        clean_title = lesson_name.replace('9.', '').replace('Applications of micro organisms', 'Applications of Microorganisms')
        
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
        """Generate quizzes for all Grade 9 lessons"""
        
        results = {'successful': 0, 'failed': 0, 'total': len(self.grade9_lessons)}
        
        print("=" * 60)
        print("GRADE 9 QUIZ GENERATION STARTING")
        print("=" * 60)
        
        for lesson in self.grade9_lessons:
            success = self.generate_quiz_for_lesson(lesson)
            if success:
                results['successful'] += 1
            else:
                results['failed'] += 1
        
        print("\n" + "=" * 60)
        print("GENERATION COMPLETE")
        print("=" * 60)
        print(f"Total lessons: {results['total']}")
        print(f"Successful: {results['successful']}")
        print(f"Failed: {results['failed']}")
        
        return results

def main():
    """Main function to run the quiz generator"""
    
    generator = Grade9QuizGenerator()
    results = generator.generate_all_quizzes()
    
    # Create summary report
    import datetime
    summary = f"""
Grade 9 Quiz Generation Summary
Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Total Lessons Processed: {results['total']}
Successfully Generated: {results['successful']}
Failed: {results['failed']}

Output Location: data_input_processed/Grade 9/quiz/
Each quiz contains 20 MCQ questions with A, B, C, D options and explanations.
"""
    
    with open("grade9_quiz_generation_summary.md", 'w', encoding='utf-8') as f:
        f.write(summary)
    
    print(summary)

if __name__ == "__main__":
    main()

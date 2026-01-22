"""
Model Paper Generator Module for Sri Lankan Science Chatbot
Generates structured model papers with multiple question types
"""

import re
import random
import json
from typing import Dict, List, Optional, Any
import logging
import sys
import os
from datetime import datetime
from pathlib import Path
import glob

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.knowledge_base import KnowledgeBase
from modules.content_retriever import ContentRetriever

class ModelPaperGenerator:
    def __init__(self, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base
        self.cr = ContentRetriever(knowledge_base)
        self.setup_logging()

    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/model_paper_generator.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def get_pre_generated_model_paper(self, grade: str, lesson: str) -> Optional[Dict[str, Any]]:
        """Check for and load a pre-generated model paper file"""
        # Define base directory for model papers
        grade_num = re.search(r'\d+', grade)
        if not grade_num:
            return None
        
        base_dir = Path("data_input_processed") / f"Grade {grade_num.group()}" / "model papers"
        
        if not base_dir.exists():
            return None
        
        # Try to find matching model paper file - exact match first
        lesson_patterns = [
            f"Grade_{grade_num.group()}_Lesson_{lesson}_Model_Paper.txt",  # Exact match
            f"Grade_{grade_num.group()}_Lesson_{lesson}.*Model_Paper.txt",
            f"Grade_{grade_num.group()}_{lesson}_Model_Paper.txt",
        ]
        
        for pattern in lesson_patterns:
            matches = list(base_dir.glob(pattern))
            if matches:
                model_paper_file = matches[0]
                try:
                    with open(model_paper_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    if content.strip():
                        self.logger.info(f"Loaded pre-generated model paper: {model_paper_file}")
                        return {
                            'success': True,
                            'grade': grade,
                            'lesson': lesson,
                            'source': 'pre_generated',
                            'file': str(model_paper_file),
                            'paper': content,
                            'content': content,
                            'generated_at': datetime.now().isoformat()
                        }
                except Exception as e:
                    self.logger.error(f"Error reading model paper file: {e}")
        
        return None

    def get_model_paper_by_lesson_number(self, grade: str, lesson_number: str) -> Optional[Dict[str, Any]]:
        """Get model paper by lesson number (e.g., '9.1', '9.10')"""
        grade_num = re.search(r'\d+', grade)
        if not grade_num:
            return None
        
        base_dir = Path("data_input_processed") / f"Grade {grade_num.group()}" / "model papers"
        
        if not base_dir.exists():
            return None
        
        # Find file matching lesson number
        pattern = f"Grade_{grade_num.group()}_Lesson_{lesson_number}_Model_Paper.txt"
        matches = list(base_dir.glob(pattern))
        
        if matches:
            try:
                with open(matches[0], 'r', encoding='utf-8') as f:
                    content = f.read()
                if content.strip():
                    return {
                        'success': True,
                        'grade': grade,
                        'lesson_number': lesson_number,
                        'source': 'pre_generated',
                        'file': str(matches[0]),
                        'content': content,
                        'generated_at': datetime.now().isoformat()
                    }
            except Exception as e:
                self.logger.error(f"Error reading model paper: {e}")
        
        return None

    def list_available_model_papers(self, grade: str) -> List[Dict[str, str]]:
        """List all available pre-generated model papers for a grade"""
        grade_num = re.search(r'\d+', grade)
        if not grade_num:
            return []
        
        base_dir = Path("data_input_processed") / f"Grade {grade_num.group()}" / "model papers"
        
        if not base_dir.exists():
            return []
        
        model_papers = []
        for file in base_dir.glob("*.txt"):
            model_papers.append({
                'file_name': file.name,
                'file_path': str(file),
                'grade': grade
            })
        
        return sorted(model_papers, key=lambda x: x['file_name'])

    def generate_model_paper(self, grade: str, lesson: str, paper_type: str = 'standard') -> Dict[str, Any]:
        """Generate a complete model paper for a specific grade and lesson"""
        self.logger.info(f"Generating {paper_type} model paper for {grade} - {lesson}")

        # First, check for pre-generated model paper
        pre_generated = self.get_pre_generated_model_paper(grade, lesson)
        if pre_generated:
            return pre_generated

        # Get content for the lesson
        content_data = self.cr.retrieve_content_for_grade(grade, lesson)

        if not content_data['found_in_current_grade']:
            return {
                'success': False,
                'message': f"No content found for '{lesson}' in Grade {grade}",
                'paper': None
            }

        # Generate paper based on type
        if paper_type == 'standard':
            paper = self._generate_standard_paper(content_data, grade, lesson)
        elif paper_type == 'advanced':
            paper = self._generate_advanced_paper(content_data, grade, lesson)
        elif paper_type == 'revision':
            paper = self._generate_revision_paper(content_data, grade, lesson)
        else:
            paper = self._generate_standard_paper(content_data, grade, lesson)

        return {
            'success': True,
            'grade': grade,
            'lesson': lesson,
            'paper_type': paper_type,
            'paper': paper,
            'generated_at': datetime.now().isoformat()
        }

    def _generate_standard_paper(self, content_data: Dict[str, Any], grade: str, lesson: str) -> Dict[str, Any]:
        """Generate a standard model paper"""
        sections = []

        # Section A: Multiple Choice Questions (20 marks)
        mcq_section = self._generate_mcq_section(content_data, 10, 2)
        sections.append(mcq_section)

        # Section B: Short Answer Questions (30 marks)
        short_answer_section = self._generate_short_answer_section(content_data, 5, 6)
        sections.append(short_answer_section)

        # Section C: Essay Questions (30 marks)
        essay_section = self._generate_essay_section(content_data, 2, 15)
        sections.append(essay_section)

        total_marks = sum(section['total_marks'] for section in sections)

        return {
            'title': f'{grade} - {lesson} Model Paper',
            'instructions': self._get_paper_instructions(),
            'sections': sections,
            'total_marks': total_marks,
            'duration': '2 hours',
            'sections_count': len(sections)
        }

    def _generate_advanced_paper(self, content_data: Dict[str, Any], grade: str, lesson: str) -> Dict[str, Any]:
        """Generate an advanced model paper with more challenging questions"""
        sections = []

        # Section A: Multiple Choice Questions (15 marks)
        mcq_section = self._generate_mcq_section(content_data, 15, 1)
        sections.append(mcq_section)

        # Section B: Structured Questions (35 marks)
        structured_section = self._generate_structured_section(content_data, 3, 10)
        sections.append(structured_section)

        # Section C: Essay Questions (40 marks)
        essay_section = self._generate_essay_section(content_data, 2, 20)
        sections.append(essay_section)

        total_marks = sum(section['total_marks'] for section in sections)

        return {
            'title': f'{grade} - {lesson} Advanced Model Paper',
            'instructions': self._get_paper_instructions(),
            'sections': sections,
            'total_marks': total_marks,
            'duration': '2.5 hours',
            'sections_count': len(sections)
        }

    def _generate_revision_paper(self, content_data: Dict[str, Any], grade: str, lesson: str) -> Dict[str, Any]:
        """Generate a revision paper with mixed question types"""
        sections = []

        # Section A: Quick Questions (25 marks)
        quick_section = self._generate_quick_section(content_data, 15, 1)
        sections.append(quick_section)

        # Section B: Application Questions (25 marks)
        application_section = self._generate_application_section(content_data, 3, 8)
        sections.append(application_section)

        # Section C: Review Questions (30 marks)
        review_section = self._generate_review_section(content_data, 2, 15)
        sections.append(review_section)

        total_marks = sum(section['total_marks'] for section in sections)

        return {
            'title': f'{grade} - {lesson} Revision Paper',
            'instructions': self._get_paper_instructions(),
            'sections': sections,
            'total_marks': total_marks,
            'duration': '1.5 hours',
            'sections_count': len(sections)
        }

    def _generate_mcq_section(self, content_data: Dict[str, Any], num_questions: int, marks_per_question: int) -> Dict[str, Any]:
        """Generate multiple choice questions section"""
        questions = []
        total_marks = num_questions * marks_per_question

        for i in range(num_questions):
            question = self._generate_mcq_question(content_data, i + 1, marks_per_question)
            if question:
                questions.append(question)

        return {
            'title': 'Section A: Multiple Choice Questions',
            'instructions': f'Choose the correct answer for each question. ({marks_per_question} marks each)',
            'questions': questions,
            'total_marks': total_marks,
            'question_count': len(questions)
        }

    def _generate_short_answer_section(self, content_data: Dict[str, Any], num_questions: int, marks_per_question: int) -> Dict[str, Any]:
        """Generate short answer questions section"""
        questions = []
        total_marks = num_questions * marks_per_question

        for i in range(num_questions):
            question = self._generate_short_answer_question(content_data, i + 1, marks_per_question)
            if question:
                questions.append(question)

        return {
            'title': 'Section B: Short Answer Questions',
            'instructions': f'Answer all questions in complete sentences. ({marks_per_question} marks each)',
            'questions': questions,
            'total_marks': total_marks,
            'question_count': len(questions)
        }

    def _generate_essay_section(self, content_data: Dict[str, Any], num_questions: int, marks_per_question: int) -> Dict[str, Any]:
        """Generate essay questions section"""
        questions = []
        total_marks = num_questions * marks_per_question

        for i in range(num_questions):
            question = self._generate_essay_question(content_data, i + 1, marks_per_question)
            if question:
                questions.append(question)

        return {
            'title': 'Section C: Essay Questions',
            'instructions': f'Answer any ONE question in detail. ({marks_per_question} marks)',
            'questions': questions,
            'total_marks': total_marks,
            'question_count': len(questions),
            'answer_one_only': True
        }

    def _generate_structured_section(self, content_data: Dict[str, Any], num_questions: int, marks_per_question: int) -> Dict[str, Any]:
        """Generate structured questions section"""
        questions = []
        total_marks = num_questions * marks_per_question

        for i in range(num_questions):
            question = self._generate_structured_question(content_data, i + 1, marks_per_question)
            if question:
                questions.append(question)

        return {
            'title': 'Section B: Structured Questions',
            'instructions': f'Answer all parts of each question. ({marks_per_question} marks each)',
            'questions': questions,
            'total_marks': total_marks,
            'question_count': len(questions)
        }

    def _generate_quick_section(self, content_data: Dict[str, Any], num_questions: int, marks_per_question: int) -> Dict[str, Any]:
        """Generate quick questions section"""
        questions = []
        total_marks = num_questions * marks_per_question

        for i in range(num_questions):
            question = self._generate_quick_question(content_data, i + 1, marks_per_question)
            if question:
                questions.append(question)

        return {
            'title': 'Section A: Quick Questions',
            'instructions': f'Answer briefly. ({marks_per_question} marks each)',
            'questions': questions,
            'total_marks': total_marks,
            'question_count': len(questions)
        }

    def _generate_application_section(self, content_data: Dict[str, Any], num_questions: int, marks_per_question: int) -> Dict[str, Any]:
        """Generate application questions section"""
        questions = []
        total_marks = num_questions * marks_per_question

        for i in range(num_questions):
            question = self._generate_application_question(content_data, i + 1, marks_per_question)
            if question:
                questions.append(question)

        return {
            'title': 'Section B: Application Questions',
            'instructions': f'Apply your knowledge to solve these problems. ({marks_per_question} marks each)',
            'questions': questions,
            'total_marks': total_marks,
            'question_count': len(questions)
        }

    def _generate_review_section(self, content_data: Dict[str, Any], num_questions: int, marks_per_question: int) -> Dict[str, Any]:
        """Generate review questions section"""
        questions = []
        total_marks = num_questions * marks_per_question

        for i in range(num_questions):
            question = self._generate_review_question(content_data, i + 1, marks_per_question)
            if question:
                questions.append(question)

        return {
            'title': 'Section C: Review Questions',
            'instructions': f'Answer any ONE question comprehensively. ({marks_per_question} marks)',
            'questions': questions,
            'total_marks': total_marks,
            'question_count': len(questions),
            'answer_one_only': True
        }

    def _generate_mcq_question(self, content_data: Dict[str, Any], question_num: int, marks: int) -> Optional[Dict[str, Any]]:
        """Generate a single MCQ"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if not topics:
            return None

        topic = random.choice(topics)
        topic_content = topic.get('content', '')

        # Extract key information
        sentences = re.split(r'[.!?]+', topic_content)
        if len(sentences) < 2:
            return None

        question_sentence = random.choice(sentences[:3]).strip()
        if len(question_sentence) < 20:
            return None

        # Create question
        question_text = f"{question_num}. {question_sentence}?"

        # Generate options
        correct_answer = self._extract_answer_from_content(question_sentence, topic_content)
        distractors = self._generate_mcq_distractors(correct_answer, content_data)

        options = [correct_answer] + distractors
        random.shuffle(options)
        correct_index = options.index(correct_answer)

        return {
            'number': question_num,
            'type': 'mcq',
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'marks': marks,
            'explanation': self._generate_mcq_explanation(topic_content, correct_answer)
        }

    def _generate_short_answer_question(self, content_data: Dict[str, Any], question_num: int, marks: int) -> Optional[Dict[str, Any]]:
        """Generate a short answer question"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if not topics:
            return None

        topic = random.choice(topics)
        topic_content = topic.get('content', '')

        question_types = [
            "Explain briefly",
            "What is the importance of",
            "Describe",
            "State two reasons for",
            "List three characteristics of"
        ]

        question_type = random.choice(question_types)
        topic_name = topic.get('title', 'this topic')

        question_text = f"{question_num}. {question_type} {topic_name.lower()}."

        return {
            'number': question_num,
            'type': 'short_answer',
            'question': question_text,
            'marks': marks,
            'expected_answer': self._extract_short_answer(topic_content, question_type),
            'lines': 4
        }

    def _generate_essay_question(self, content_data: Dict[str, Any], question_num: int, marks: int) -> Optional[Dict[str, Any]]:
        """Generate an essay question"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if len(topics) < 2:
            return None

        # Select multiple topics for comprehensive question
        selected_topics = random.sample(topics, min(2, len(topics)))
        topic_names = [t.get('title', '') for t in selected_topics]
        topic_names = [name for name in topic_names if name]

        if not topic_names:
            return None

        question_text = f"{question_num}. Discuss the relationship between {' and '.join(topic_names).lower()}."

        return {
            'number': question_num,
            'type': 'essay',
            'question': question_text,
            'marks': marks,
            'lines': 15,
            'key_points': self._extract_essay_key_points(selected_topics)
        }

    def _generate_structured_question(self, content_data: Dict[str, Any], question_num: int, marks: int) -> Optional[Dict[str, Any]]:
        """Generate a structured question with sub-parts"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if not topics:
            return None

        topic = random.choice(topics)
        topic_content = topic.get('content', '')

        # Create question with parts
        question_text = f"{question_num}. {topic.get('title', 'This topic')}"

        parts = []
        parts.append({
            'part': 'a',
            'question': 'Define this concept.',
            'marks': 2
        })
        parts.append({
            'part': 'b',
            'question': 'Explain its importance.',
            'marks': 3
        })
        parts.append({
            'part': 'c',
            'question': 'Give two examples.',
            'marks': 3
        })
        parts.append({
            'part': 'd',
            'question': 'Describe one application.',
            'marks': 2
        })

        return {
            'number': question_num,
            'type': 'structured',
            'question': question_text,
            'parts': parts,
            'marks': marks,
            'total_parts': len(parts)
        }

    def _generate_quick_question(self, content_data: Dict[str, Any], question_num: int, marks: int) -> Optional[Dict[str, Any]]:
        """Generate a quick question"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if not topics:
            return None

        topic = random.choice(topics)
        topic_content = topic.get('content', '')

        quick_questions = [
            f"{question_num}. What is {topic.get('title', 'this').lower()}?",
            f"{question_num}. Name two types of {topic.get('title', 'this').lower()}.",
            f"{question_num}. State one property of {topic.get('title', 'this').lower()}.",
            f"{question_num}. When does {topic.get('title', 'this').lower()} occur?"
        ]

        question_text = random.choice(quick_questions)

        return {
            'number': question_num,
            'type': 'quick',
            'question': question_text,
            'marks': marks,
            'lines': 2
        }

    def _generate_application_question(self, content_data: Dict[str, Any], question_num: int, marks: int) -> Optional[Dict[str, Any]]:
        """Generate an application question"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if not topics:
            return None

        topic = random.choice(topics)

        application_questions = [
            f"{question_num}. How would you apply the principles of {topic.get('title', 'this topic').lower()} in daily life?",
            f"{question_num}. Design an experiment to demonstrate {topic.get('title', 'this concept').lower()}.",
            f"{question_num}. Solve this problem using {topic.get('title', 'this concept').lower()}: [Problem scenario]",
            f"{question_num}. Explain how {topic.get('title', 'this concept').lower()} affects the environment."
        ]

        question_text = random.choice(application_questions)

        return {
            'number': question_num,
            'type': 'application',
            'question': question_text,
            'marks': marks,
            'lines': 6
        }

    def _generate_review_question(self, content_data: Dict[str, Any], question_num: int, marks: int) -> Optional[Dict[str, Any]]:
        """Generate a review question"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if len(topics) < 3:
            return None

        # Select multiple topics for review
        selected_topics = random.sample(topics, 3)
        topic_names = [t.get('title', '') for t in selected_topics]

        question_text = f"{question_num}. Write a comprehensive review of {' , '.join(topic_names).lower()} and their interrelationships."

        return {
            'number': question_num,
            'type': 'review',
            'question': question_text,
            'marks': marks,
            'lines': 20,
            'key_topics': topic_names
        }

    # Helper methods
    def _extract_answer_from_content(self, question: str, content: str) -> str:
        """Extract answer from content"""
        sentences = re.split(r'[.!?]+', content)
        for sentence in sentences:
            if len(sentence.strip()) > 10:
                return sentence.strip()[:50]
        return "The correct answer based on the content"

    def _generate_mcq_distractors(self, correct_answer: str, content_data: Dict[str, Any]) -> List[str]:
        """Generate distractors for MCQ"""
        distractors = []

        if content_data.get('relevant_content'):
            other_content = content_data['relevant_content'][0]['file_data']
            topics = other_content.get('topics', [])

            for topic in topics:
                content = topic.get('content', '')
                sentences = re.split(r'[.!?]+', content)
                for sentence in sentences:
                    if len(sentence.strip()) > 10 and sentence.strip() != correct_answer:
                        distractors.append(sentence.strip()[:50])
                        if len(distractors) >= 3:
                            break
                if len(distractors) >= 3:
                    break

        while len(distractors) < 3:
            distractors.append(f"Incorrect option {len(distractors) + 1}")

        return distractors[:3]

    def _generate_mcq_explanation(self, content: str, correct_answer: str) -> str:
        """Generate explanation for MCQ"""
        return f"This is explained in the lesson content about this topic."

    def _extract_short_answer(self, content: str, question_type: str) -> str:
        """Extract expected short answer"""
        sentences = re.split(r'[.!?]+', content)
        relevant_sentences = []

        for sentence in sentences:
            if len(sentence.strip()) > 15:
                relevant_sentences.append(sentence.strip())

        if relevant_sentences:
            return " ".join(relevant_sentences[:2])
        return "Answer based on lesson content"

    def _extract_essay_key_points(self, topics: List[Dict[str, Any]]) -> List[str]:
        """Extract key points for essay questions"""
        key_points = []
        for topic in topics:
            content = topic.get('content', '')
            sentences = re.split(r'[.!?]+', content)
            if sentences:
                key_points.append(sentences[0].strip()[:100])
        return key_points

    def _get_paper_instructions(self) -> str:
        """Get standard paper instructions"""
        return """
        GENERAL INSTRUCTIONS:
        1. Answer all questions in the spaces provided.
        2. Write legibly and use correct grammar and spelling.
        3. Manage your time wisely.
        4. Check your work before submitting.

        MARKING SCHEME:
        - Clear, accurate and relevant answers will score full marks.
        - Partially correct answers will score partial marks.
        - Incorrect or irrelevant answers will score zero marks.
        """

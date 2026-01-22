"""
Quiz Generator Module for Sri Lankan Science Chatbot
Generates multiple choice questions for quiz practice
Updated for Grade 6 specific content and age-appropriate questions
"""

import re
import random
import json
from typing import Dict, List, Optional, Any
import logging
import sys
import os

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.knowledge_base import KnowledgeBase
from modules.content_retriever import ContentRetriever
from grade6_question_templates import Grade6QuestionTemplates

class QuizGenerator:
    def __init__(self, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base
        self.cr = ContentRetriever(knowledge_base)
        self.grade6_templates = Grade6QuestionTemplates()
        self.setup_logging()
        self.logger.info("Quiz Generator initialized with Grade 6 templates")

    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/quiz_generator.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def _get_lesson_content_by_name(self, grade: str, lesson: str) -> Dict[str, Any]:
        """Get lesson content by searching for lesson name in knowledge base"""
        # Format grade string consistently - avoid double "Grade" prefix
        if str(grade).startswith("Grade "):
            grade_key = grade
        else:
            grade_key = f"Grade {grade}"
        
        # Get all lessons for this grade
        lessons = self.kb.get_lessons_by_grade(grade_key)
        
        relevant_content = []
        found_lesson = None
        
        # Search for lesson by name
        for file_data in lessons:
            lesson_name = file_data.get('metadata', {}).get('lesson', '').lower()
            # Also check source file name
            source_file = file_data.get('metadata', {}).get('source_file', '').lower()
            
            # Check if the lesson matches our search term
            if (lesson.lower() in lesson_name or 
                lesson.lower() in source_file or
                any(lesson.lower() in topic.get('title', '').lower() for topic in file_data.get('topics', []))):
                
                found_lesson = file_data
                break
        
        if found_lesson:
            # Create content data structure similar to what content retriever returns
            relevant_content.append({
                'file_data': found_lesson,
                'relevance_score': 1.0
            })
        
        return {
            'grade': grade_key,
            'question': lesson,
            'concepts': self.cr.extract_key_concepts(lesson),
            'relevant_content': relevant_content,
            'found_in_current_grade': len(relevant_content) > 0
        }

    def generate_quiz_questions(self, grade: str, lesson: str, num_questions: int = 7) -> Dict[str, Any]:
        """Generate a set of quiz questions for a specific grade and lesson"""
        self.logger.info(f"Generating {num_questions} quiz questions for {grade} - {lesson}")

        # Get content for the lesson - search by lesson name in knowledge base
        content_data = self._get_lesson_content_by_name(grade, lesson)
        
        if not content_data['found_in_current_grade']:
            return {
                'success': False,
                'message': f"No content found for '{lesson}' in {content_data['grade']}",
                'questions': []
            }

        # Generate different types of questions
        questions = []
        question_types = ['multiple_choice', 'true_false', 'definition', 'conceptual']

        for i in range(num_questions):
            question_type = random.choice(question_types)
            question = None

            if question_type == 'multiple_choice':
                question = self._generate_multiple_choice_question(content_data)
            elif question_type == 'true_false':
                question = self._generate_true_false_question(content_data)
            elif question_type == 'definition':
                question = self._generate_definition_question(content_data)
            elif question_type == 'conceptual':
                question = self._generate_conceptual_question(content_data)

            if question:
                question['id'] = f"q{i+1}"
                questions.append(question)

        # Shuffle questions for variety
        random.shuffle(questions)

        return {
            'success': True,
            'grade': grade,
            'lesson': lesson,
            'questions': questions,
            'total_questions': len(questions)
        }

    # Grade 6 Specific Methods
    
    def generate_grade6_quiz_questions(self, grade: str, lesson: str, num_questions: int = 7) -> Dict[str, Any]:
        """Generate Grade 6 specific quiz questions with appropriate difficulty and content"""
        self.logger.info(f"Generating Grade 6 specific quiz for {grade} - {lesson}")
        
        # Get content for the lesson - search by lesson name in knowledge base
        content_data = self._get_lesson_content_by_name(grade, lesson)
        
        if not content_data['found_in_current_grade']:
            return {
                'success': False,
                'message': f"No content found for '{lesson}' in {content_data['grade']}",
                'questions': []
            }
        
        # Generate questions with Grade 6 specific patterns
        questions = []
        
        # Mix of question types for Grade 6
        question_types = ['multiple_choice', 'true_false', 'definition', 'activity_based']
        
        for i in range(num_questions):
            question_type = random.choice(question_types)
            question = None
            
            if question_type == 'multiple_choice':
                question = self._generate_grade6_multiple_choice(content_data)
            elif question_type == 'true_false':
                question = self._generate_grade6_true_false(content_data)
            elif question_type == 'definition':
                question = self._generate_grade6_definition(content_data)
            elif question_type == 'activity_based':
                question = self._generate_activity_based_question(content_data)
            
            if question and self.grade6_templates.is_grade6_appropriate(question['question']):
                question['id'] = f"q{i+1}"
                questions.append(question)
        
        # Shuffle questions for variety
        random.shuffle(questions)
        
        return {
            'success': True,
            'grade': grade,
            'lesson': lesson,
            'questions': questions,
            'total_questions': len(questions),
            'grade_level': 'Grade 6',
            'age_group': '11-12 years'
        }

    def _generate_grade6_multiple_choice(self, content_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate Grade 6 appropriate multiple choice questions"""
        if not content_data.get('relevant_content'):
            return None
        
        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])
        
        if not topics:
            return None
        
        topic = random.choice(topics)
        topic_title = topic.get('title', '')
        topic_content = topic.get('content', '')
        
        # Extract simple facts suitable for Grade 6
        sentences = re.split(r'[.!?]+', topic_content)
        simple_facts = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            # Keep sentences simple for Grade 6
            if (20 < len(sentence) < 80 and 
                not any(word in sentence.lower() for word in ['however', 'therefore', 'consequently', 'moreover'])):
                simple_facts.append(sentence)
        
        if not simple_facts:
            return None
        
        # Choose a fact for the question
        question_fact = random.choice(simple_facts[:3])  # Use first few for simplicity
        
        # Create simple Grade 6 question
        if 'is' in question_fact.lower():
            question_text = f"What is {question_fact.split('is')[0].strip().lower()}?"
        elif 'are' in question_fact.lower():
            question_text = f"What are {question_fact.split('are')[0].strip().lower()}?"
        else:
            question_text = f"Which of these is correct about {topic_title.lower()}?"
        
        # Extract correct answer (simplified for Grade 6)
        correct_answer = self._extract_grade6_answer(question_fact)
        
        # Generate simple distractors
        distractors = self._generate_grade6_distractors(correct_answer, topic_content)
        
        # Combine and shuffle options
        options = [correct_answer] + distractors
        random.shuffle(options)
        correct_index = options.index(correct_answer)
        
        return {
            'type': 'multiple_choice',
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'explanation': f"This is explained in the lesson: {question_fact}",
            'topic': topic_title,
            'grade_level': 'Grade 6'
        }

    def _generate_grade6_true_false(self, content_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate Grade 6 appropriate true/false questions"""
        if not content_data.get('relevant_content'):
            return None
        
        best_content = content_data['relevant_content'][0]
        topics = best_content['file_data'].get('topics', [])
        
        if not topics:
            return None
        
        topic = random.choice(topics)
        topic_content = topic.get('content', '')
        
        # Extract simple facts
        sentences = re.split(r'[.!?]+', topic_content)
        simple_facts = [s.strip() for s in sentences if 15 < len(s.strip()) < 60]
        
        if len(simple_facts) < 2:
            return None
        
        # Choose a fact and make it true or false
        correct_fact = random.choice(simple_facts)
        is_true = random.choice([True, False])
        
        if is_true:
            question_text = f"True or False: {correct_fact}"
            correct_answer = 0  # True
            explanation = f"This is true. {correct_fact}"
        else:
            # Create simple false statement
            false_statement = self._create_simple_false_statement(correct_fact)
            question_text = f"True or False: {false_statement}"
            correct_answer = 1  # False
            explanation = f"This is false. The correct information is: {correct_fact}"
        
        return {
            'type': 'true_false',
            'question': question_text,
            'options': ['True', 'False'],
            'correct_answer': correct_answer,
            'explanation': explanation,
            'topic': topic.get('title', ''),
            'grade_level': 'Grade 6'
        }

    def _generate_grade6_definition(self, content_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate Grade 6 appropriate definition questions"""
        if not content_data.get('relevant_content'):
            return None
        
        best_content = content_data['relevant_content'][0]
        topics = best_content['file_data'].get('topics', [])
        
        if not topics:
            return None
        
        # Get Grade 6 vocabulary terms
        grade6_terms = []
        for topic in topics:
            content = topic.get('content', '')
            # Extract simple definitions
            definitions = self._extract_grade6_definitions(content)
            grade6_terms.extend(definitions.items())
        
        if not grade6_terms:
            return None
        
        # Choose a random definition
        term, definition = random.choice(grade6_terms)
        
        # Create simple question
        question_text = f"What is '{term}'?"
        
        # Generate options
        options = [definition]
        distractors = self._generate_simple_definition_distractors(definition, [term])
        options.extend(distractors)
        random.shuffle(options)
        correct_index = options.index(definition)
        
        return {
            'type': 'definition',
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'explanation': f"The definition of '{term}' is: {definition}",
            'topic': 'Definitions',
            'grade_level': 'Grade 6'
        }

    def _generate_activity_based_question(self, content_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate questions based on textbook activities"""
        if not content_data.get('relevant_content'):
            return None
        
        best_content = content_data['relevant_content'][0]
        topics = best_content['file_data'].get('topics', [])
        
        if not topics:
            return None
        
        topic = random.choice(topics)
        topic_content = topic.get('content', '')
        
        # Look for activity sections
        activity_questions = self.grade6_templates.get_activity_based_questions(topic_content)
        
        if not activity_questions:
            # Create a generic activity question
            question_text = f"What did you learn from the activity about {topic.get('title', 'this topic')}?"
            correct_answer = "The activity helped us understand the concept better"
            distractors = [
                "The activity was just for fun",
                "We didn't learn anything from the activity",
                "The activity was too difficult"
            ]
        else:
            # Use one of the extracted activity questions
            question_text = random.choice(activity_questions)
            
            # Extract answer from content
            correct_answer = self._extract_activity_answer(question_text, topic_content)
            distractors = self._generate_activity_distractors(correct_answer, topic_content)
        
        options = [correct_answer] + distractors
        random.shuffle(options)
        correct_index = options.index(correct_answer)
        
        return {
            'type': 'activity_based',
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'explanation': f"This relates to the activities described in the lesson.",
            'topic': topic.get('title', ''),
            'grade_level': 'Grade 6'
        }

    def _extract_grade6_answer(self, fact: str) -> str:
        """Extract simple answers suitable for Grade 6"""
        # For Grade 6, keep answers simple and direct
        if len(fact.split()) <= 6:
            return fact
        else:
            # Return first meaningful part
            words = fact.split()
            return " ".join(words[:4]) + "..."

    def _generate_grade6_distractors(self, correct_answer: str, content: str) -> List[str]:
        """Generate simple distractors for Grade 6"""
        distractors = []
        
        # Simple incorrect options based on common misconceptions
        if 'solid' in correct_answer.lower():
            distractors = ['liquid', 'gas', 'energy']
        elif 'liquid' in correct_answer.lower():
            distractors = ['solid', 'gas', 'matter']
        elif 'gas' in correct_answer.lower():
            distractors = ['solid', 'liquid', 'energy']
        elif 'living' in correct_answer.lower():
            distractors = ['non-living', 'energy', 'matter']
        else:
            # Generic distractors
            distractors = [
                f"Not {correct_answer.lower()}",
                "Something else entirely",
                "None of the above"
            ]
        
        return distractors[:3]

    def _create_simple_false_statement(self, fact: str) -> str:
        """Create simple false statements for Grade 6"""
        simple_modifications = [
            lambda x: x.replace("is", "is not"),
            lambda x: x.replace("are", "are not"),
            lambda x: x.replace("can", "cannot")
        ]
        
        for mod in simple_modifications:
            modified = mod(fact)
            if modified != fact:
                return modified
        
        return fact + " is false"

    def _extract_grade6_definitions(self, text: str) -> Dict[str, str]:
        """Extract simple definitions suitable for Grade 6"""
        definitions = {}
        
        # Simple patterns for Grade 6 level definitions
        patterns = [
            r'(\w+)\s+is\s+([^.!?]{10,50})',
            r'(\w+)\s+means\s+([^.!?]{10,50})'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for term, definition in matches:
                term = term.strip()
                definition = definition.strip()
                if len(term) > 2 and len(definition) > 10:
                    definitions[term] = definition
        
        return definitions

    def _generate_simple_definition_distractors(self, correct_definition: str, existing_terms: List[str]) -> List[str]:
        """Generate simple distractors for definition questions"""
        distractors = []
        
        # Simple wrong definitions
        distractors = [
            "A type of energy",
            "Something that moves",
            "Not important for living things"
        ]
        
        return distractors[:2]

    def _extract_activity_answer(self, question: str, content: str) -> str:
        """Extract answers related to activities"""
        # Look for activity outcomes in content
        if "conclusion" in content.lower():
            sentences = re.split(r'[.!?]+', content)
            for sentence in sentences:
                if "conclusion" in sentence.lower() or "observe" in sentence.lower():
                    return sentence.strip()
        
        # Default answer
        return "The activity helped us understand the concept better"

    def _generate_activity_distractors(self, correct_answer: str, content: str) -> List[str]:
        """Generate distractors for activity-based questions"""
        return [
            "The activity was confusing",
            "We didn't understand the activity",
            "The activity was not helpful"
        ]

    def _generate_multiple_choice_question(self, content_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate a multiple choice question"""
        if not content_data.get('relevant_content'):
            return None

        # Get random topic from content
        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if not topics:
            return None

        topic = random.choice(topics)
        topic_title = topic.get('title', '')
        topic_content = topic.get('content', '')

        # Extract key concepts from the topic
        sentences = re.split(r'[.!?]+', topic_content)
        if len(sentences) < 2:
            return None

        # Choose a random sentence as the basis for the question
        question_sentence = random.choice(sentences[:3]).strip()
        if len(question_sentence) < 20:
            return None

        # Create different types of multiple choice questions
        question_type = random.choice(['what_is', 'which_is', 'how_does', 'why_does'])

        if question_type == 'what_is':
            question_text = f"What is {question_sentence.lower()}?"
        elif question_type == 'which_is':
            question_text = f"Which of the following is {question_sentence.lower()}?"
        elif question_type == 'how_does':
            question_text = f"How does {question_sentence.lower()}?"
        else:
            question_text = f"Why does {question_sentence.lower()}?"

        # Generate options
        correct_answer = self._extract_correct_answer(question_sentence, topic_content)

        # Generate distractors (wrong answers)
        distractors = self._generate_distractors(correct_answer, content_data)

        # Combine and shuffle options
        options = [correct_answer] + distractors
        random.shuffle(options)

        # Find correct answer index
        correct_index = options.index(correct_answer)

        return {
            'type': 'multiple_choice',
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'explanation': self._generate_explanation(topic_content, correct_answer),
            'topic': topic_title
        }

    def _generate_true_false_question(self, content_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate a true/false question"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if not topics:
            return None

        topic = random.choice(topics)
        topic_content = topic.get('content', '')

        # Extract facts from content
        sentences = re.split(r'[.!?]+', topic_content)
        facts = [s.strip() for s in sentences if len(s.strip()) > 20]

        if len(facts) < 2:
            return None

        # Choose a fact and decide whether to make it true or false
        correct_fact = random.choice(facts)
        is_true = random.choice([True, False])

        if is_true:
            question_text = f"True or False: {correct_fact}"
            correct_answer = 0  # True
            explanation = f"This is true. {self._generate_explanation(topic_content, correct_fact)}"
        else:
            # Create a false statement by modifying the fact
            false_statement = self._create_false_statement(correct_fact)
            question_text = f"True or False: {false_statement}"
            correct_answer = 1  # False
            explanation = f"This is false. The correct information is: {correct_fact}"

        return {
            'type': 'true_false',
            'question': question_text,
            'options': ['True', 'False'],
            'correct_answer': correct_answer,
            'explanation': explanation,
            'topic': topic.get('title', '')
        }

    def _generate_definition_question(self, content_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate a definition-based question"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if not topics:
            return None

        # Look for definition patterns in content
        all_content = ""
        for topic in topics:
            all_content += topic.get('content', '') + " "

        # Extract potential terms and definitions
        definitions = self._extract_definitions(all_content)

        if not definitions:
            return None

        # Choose a random definition
        term, definition = random.choice(list(definitions.items()))

        # Create question
        question_text = f"What is the definition of '{term}'?"

        # Generate options
        options = [definition]
        distractors = self._generate_definition_distractors(definition, all_content)
        options.extend(distractors)
        random.shuffle(options)

        correct_index = options.index(definition)

        return {
            'type': 'definition',
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'explanation': f"The definition of '{term}' is: {definition}",
            'topic': 'Definitions'
        }

    def _generate_conceptual_question(self, content_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate a conceptual understanding question"""
        if not content_data.get('relevant_content'):
            return None

        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        topics = file_data.get('topics', [])

        if not topics:
            return None

        topic = random.choice(topics)
        topic_title = topic.get('title', '')
        topic_content = topic.get('content', '')

        # Generate conceptual questions
        concepts = ['importance', 'function', 'process', 'characteristics', 'examples']

        concept = random.choice(concepts)
        question_text = f"What is the {concept} of {topic_title.lower()}?"

        # Extract relevant information
        relevant_info = self._extract_relevant_info(topic_content, concept)

        if not relevant_info:
            return None

        # Create multiple choice options
        options = [relevant_info]
        distractors = self._generate_distractors(relevant_info, content_data)
        options.extend(distractors)
        random.shuffle(options)

        correct_index = options.index(relevant_info)

        return {
            'type': 'conceptual',
            'question': question_text,
            'options': options,
            'correct_answer': correct_index,
            'explanation': f"The {concept} of {topic_title.lower()} is: {relevant_info}",
            'topic': topic_title
        }

    def _extract_correct_answer(self, question_sentence: str, context: str) -> str:
        """Extract the correct answer from context"""
        # This is a simplified implementation
        # In a real system, this would use NLP techniques

        # Look for key information in the sentence
        words = question_sentence.split()
        if len(words) > 5:
            # Return a key phrase
            return " ".join(words[2:5])  # Simple extraction
        else:
            return question_sentence

    def _generate_distractors(self, correct_answer: str, content_data: Dict[str, Any]) -> List[str]:
        """Generate wrong answer options (distractors)"""
        distractors = []

        # Get other content to create distractors
        if content_data.get('relevant_content'):
            other_content = content_data['relevant_content'][0]['file_data']

            # Extract different facts from other topics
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

        # If we don't have enough distractors, create generic ones
        while len(distractors) < 3:
            if "not" in correct_answer.lower():
                distractors.append(correct_answer.replace("not", ""))
            else:
                distractors.append(f"Not {correct_answer.lower()}")
            if len(distractors) >= 3:
                break

        return distractors[:3]

    def _generate_explanation(self, context: str, correct_answer: str) -> str:
        """Generate an explanation for the correct answer"""
        # Find relevant context
        sentences = re.split(r'[.!?]+', context)
        relevant_sentences = []

        for sentence in sentences:
            if any(word in sentence.lower() for word in correct_answer.lower().split()):
                relevant_sentences.append(sentence.strip())

        if relevant_sentences:
            return " ".join(relevant_sentences[:2])
        else:
            return f"This is explained in the lesson content about this topic."

    def _create_false_statement(self, fact: str) -> str:
        """Create a false statement by modifying a true fact"""
        # Simple modifications to create false statements
        modifications = [
            lambda x: x.replace("is", "is not"),
            lambda x: x.replace("are", "are not"),
            lambda x: x.replace("can", "cannot"),
            lambda x: x.replace("has", "does not have"),
            lambda x: x.replace("have", "do not have")
        ]

        for mod in modifications:
            modified = mod(fact)
            if modified != fact:
                return modified

        # If no modification worked, add "not" somewhere
        words = fact.split()
        if len(words) > 2:
            insert_pos = len(words) // 2
            words.insert(insert_pos, "not")
            return " ".join(words)

        return fact

    def _extract_definitions(self, text: str) -> Dict[str, str]:
        """Extract term-definition pairs from text"""
        definitions = {}

        # Look for patterns like "X is Y" or "X means Y"
        patterns = [
            r'(\w+)\s+is\s+([^.!?]*)',
            r'(\w+)\s+means\s+([^.!?]*)',
            r'(\w+)\s+refers\s+to\s+([^.!?]*)'
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for term, definition in matches:
                term = term.strip()
                definition = definition.strip()
                if len(term) > 2 and len(definition) > 10:
                    definitions[term] = definition

        return definitions

    def _generate_definition_distractors(self, correct_definition: str, context: str) -> List[str]:
        """Generate distractors for definition questions"""
        distractors = []

        # Get other definitions from context
        all_definitions = self._extract_definitions(context)
        definitions_list = list(all_definitions.values())

        # Use other definitions as distractors
        for defn in definitions_list:
            if defn != correct_definition and len(defn) > 10:
                distractors.append(defn)
                if len(distractors) >= 2:
                    break

        # If not enough, create modified versions
        while len(distractors) < 2:
            if "not" in correct_definition.lower():
                distractors.append(correct_definition.replace("not", ""))
            else:
                distractors.append(f"This is not {correct_definition.lower()}")

        return distractors[:2]

    def _extract_relevant_info(self, content: str, concept: str) -> Optional[str]:
        """Extract relevant information for a specific concept"""
        sentences = re.split(r'[.!?]+', content)

        # Look for sentences containing the concept or related words
        concept_keywords = {
            'importance': ['important', 'significant', 'essential', 'helps'],
            'function': ['function', 'role', 'purpose', 'used for'],
            'process': ['process', 'steps', 'how', 'occurs'],
            'characteristics': ['characteristics', 'features', 'properties', 'has'],
            'examples': ['example', 'such as', 'like', 'for instance']
        }

        keywords = concept_keywords.get(concept, [concept])

        relevant_sentences = []
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in keywords):
                relevant_sentences.append(sentence.strip())

        if relevant_sentences:
            return relevant_sentences[0][:100]  # Return first relevant sentence, truncated

        return None

    def evaluate_answer(self, question, user_answer) -> Dict[str, Any]:
        """Evaluate a user's answer to a quiz question
        
        Args:
            question: Either a Dict with question data or just the question text (str)
            user_answer: Either an int (index) or str (letter like 'A', 'B', 'C', 'D')
        """
        # Handle case where question is just a string (from API)
        if isinstance(question, str):
            # When called from API with just question text, we can't fully evaluate
            # Return a basic response - the frontend handles the actual comparison
            return {
                'correct': False,
                'feedback': 'Answer recorded',
                'correct_answer': user_answer,
                'explanation': ''
            }
        
        correct_answer = question.get('correct_answer')
        
        # Handle letter answers (A, B, C, D)
        if isinstance(user_answer, str) and len(user_answer) == 1 and user_answer.upper() in 'ABCD':
            user_answer_letter = user_answer.upper()
            
            # If correct_answer is also a letter
            if isinstance(correct_answer, str) and len(correct_answer) == 1 and correct_answer.upper() in 'ABCD':
                is_correct = user_answer_letter == correct_answer.upper()
            # If correct_answer is an index
            elif isinstance(correct_answer, int):
                user_answer_index = ord(user_answer_letter) - ord('A')
                is_correct = user_answer_index == correct_answer
                correct_answer = chr(ord('A') + correct_answer)  # Convert to letter for response
            else:
                is_correct = False
        # Handle index answers
        elif isinstance(user_answer, int):
            if isinstance(correct_answer, int):
                is_correct = user_answer == correct_answer
            elif isinstance(correct_answer, str) and len(correct_answer) == 1:
                correct_index = ord(correct_answer.upper()) - ord('A')
                is_correct = user_answer == correct_index
            else:
                is_correct = False
        else:
            is_correct = str(user_answer) == str(correct_answer)

        if is_correct:
            return {
                'correct': True,
                'feedback': 'Correct! Well done!',
                'correct_answer': correct_answer,
                'explanation': question.get('explanation', '')
            }
        else:
            return {
                'correct': False,
                'feedback': 'Incorrect. Let\'s learn from this!',
                'correct_answer': correct_answer,
                'explanation': question.get('explanation', '')
            }
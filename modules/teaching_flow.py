"""
Interactive Teaching Flow Module for Sri Lankan Science Chatbot
Manages the complete teaching interaction with students
"""

import json
import re
import sys
import os
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.knowledge_base import KnowledgeBase
from modules.content_retriever import ContentRetriever

class TeachingFlow:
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
                logging.FileHandler('logs/teaching_flow.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def start_teaching_session(self, grade: str, topic: str) -> Dict[str, Any]:
        """Start a new teaching session for a specific grade and topic"""
        self.logger.info(f"Starting teaching session - Grade: {grade}, Topic: {topic}")

        # Get content for the topic
        content = self.cr.retrieve_content_for_grade(grade, topic)

        if not content['found_in_current_grade']:
            return {
                'success': False,
                'message': f"No content found for '{topic}' in Grade {grade}",
                'suggestions': self._suggest_alternative_topics(grade)
            }

        # Generate teaching flow with enhanced structure
        session = {
            'session_id': self._generate_session_id(),
            'grade': grade,
            'topic': topic,
            'content': content,
            'current_step': 'explanation',  # Start directly with explanation
            'steps_completed': [],
            'student_responses': [],
            'practical_activities': [],
            'interactive_questions': [],
            'understanding_checked': False,
            'started_at': datetime.now().isoformat()
        }

        # Get practical activities
        activities = self.cr.suggest_practical_activity(grade, topic)
        if activities['found']:
            session['practical_activities'].append(activities)

        # Generate initial explanation response
        initial_response = self._generate_step_by_step_explanation(content)

        return {
            'success': True,
            'session': session,
            'response': initial_response
        }
    
    def continue_teaching_session(self, session: Dict[str, Any], student_input: str, input_type: str = 'answer') -> Dict[str, Any]:
        """Continue an existing teaching session with student input"""
        self.logger.info(f"Continuing session - Input type: {input_type}, Input: {student_input[:100]}...")
        
        # Record student response
        session['student_responses'].append({
            'input': student_input,
            'type': input_type,
            'timestamp': datetime.now().isoformat()
        })
        
        # Process based on current step
        if session['current_step'] == 'explanation':
            return self._handle_explanation_response(session, student_input)
        elif session['current_step'] == 'understanding_check':
            return self._handle_understanding_check_response(session, student_input)
        elif session['current_step'] == 'waiting_understanding_choice':
            return self._handle_understanding_choice_response(session, student_input)
        elif session['current_step'] == 'question_choice':
            return self._handle_question_choice_response(session, student_input)
        elif session['current_step'] == 'interactive_question':
            return self._handle_interactive_question_response(session, student_input)
        elif session['current_step'] == 'activity':
            return self._handle_activity_response(session, student_input)
        elif session['current_step'] == 'completion':
            return self._handle_completion_response(session, student_input)
        else:
            return self._handle_general_response(session, student_input)
    
    def _generate_step_by_step_explanation(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Generate step-by-step explanation with definitions and activities"""
        if not content.get('relevant_content'):
            return {
                'type': 'explanation',
                'content': "I couldn't find detailed information in the textbook for your question.",
                'message': "Let's explore this topic step by step!",
                'next_step': 'understanding_check'
            }

        best_content = content['relevant_content'][0]
        file_data = best_content['file_data']

        # Get topic content
        topics = file_data.get('topics', [])
        explanation_parts = []

        for i, topic in enumerate(topics[:3], 1):  # Limit to 3 main topics
            title = topic.get('title', f'Step {i}')
            content_text = topic.get('content', '')

            # Add step-by-step explanation
            step_explanation = f"""
**Step {i}: {title}**

{content_text[:300]}..."""  # Truncate for readability

            # Add definitions if available
            definitions = self._extract_scientific_definitions(content_text)
            if definitions:
                step_explanation += f"\n\n**Key Terms:**\n"
                for term, definition in definitions.items():
                    sinhala = self._get_sinhala_meaning(term)
                    step_explanation += f"- **{term}**: {definition}"
                    if sinhala:
                        step_explanation += f" (සිංහලෙන්: {sinhala})"
                    step_explanation += "\n"

            explanation_parts.append(step_explanation)

        # Combine explanation
        full_explanation = "\n\n".join(explanation_parts)

        # Add practical activity if available
        activity_suggestion = ""
        if self.cr.suggest_practical_activity(content['grade'], content['question'])['found']:
            activity_suggestion = "\n\n**🎯 Practical Activity Available!**\nAfter learning this, we can try a hands-on activity together!"

        return {
            'type': 'step_by_step_explanation',
            'content': full_explanation + activity_suggestion,
            'message': f"Let's learn about {content['question'].replace('What are', '').replace('What is', '').strip()} step by step! 🌟",
            'next_step': 'understanding_check'
        }

    def _extract_scientific_definitions(self, text: str) -> Dict[str, str]:
        """Extract scientific terms and their definitions from text"""
        definitions = {}

        # Common scientific terms that might have definitions
        scientific_terms = [
            'photosynthesis', 'respiration', 'digestion', 'circulation',
            'reproduction', 'growth', 'development', 'adaptation',
            'energy', 'force', 'motion', 'matter', 'atom', 'cell',
            'organism', 'ecosystem', 'environment', 'conservation'
        ]

        text_lower = text.lower()
        for term in scientific_terms:
            if term in text_lower:
                # Try to find definition pattern (term: definition)
                term_pattern = rf'\b{term}\b[^.]*\.?'
                match = re.search(term_pattern, text, re.IGNORECASE)
                if match:
                    definitions[term.title()] = match.group().strip()

        return definitions

    def _get_sinhala_meaning(self, term: str) -> Optional[str]:
        """Get Sinhala meaning for scientific terms"""
        # Placeholder for Sinhala meanings - would need to be added to knowledge base
        sinhala_dict = {
            'Photosynthesis': 'සූර්යාශ්‍රිතික ක්‍රියාව',
            'Respiration': 'ශ්වසනය',
            'Digestion': 'ජීර්ණය',
            'Cell': 'කෝෂය',
            'Energy': 'ශක්තිය',
            'Force': 'බලශක්තිය',
            'Matter': 'ද්‍රව්‍යය',
            'Organism': 'ජීවියා'
        }

        return sinhala_dict.get(term.title())

    def _ask_understanding_check(self, session: Dict[str, Any]) -> Dict[str, Any]:
        """Ask if student wants understanding check"""
        return {
            'type': 'understanding_check',
            'content': "Do you want me to check your understanding?",
            'message': "Great! Now that we've learned about this topic together...",
            'options': ['yes', 'no'],
            'next_step': 'waiting_understanding_choice'
        }
    
    def _handle_introduction_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle student response to introduction"""
        session['current_step'] = 'explanation'
        session['steps_completed'].append('introduction')
        
        # Check if student has questions
        if '?' in student_input.lower() or 'what' in student_input.lower() or 'how' in student_input.lower():
            # Treat as a question about the topic
            content = self.cr.retrieve_content_for_grade(session['grade'], student_input)
            explanation = self.cr.generate_explanation(content, simple=True)
            
            return {
                'success': True,
                'session': session,
                'response': {
                    'type': 'detailed_explanation',
                    'content': explanation,
                    'message': "That's a great question! Let me explain in more detail:",
                    'next_step': 'activity'
                }
            }
        
        # Continue with activity
        activity_response = self._suggest_next_activity(session)
        return {
            'success': True,
            'session': session,
            'response': activity_response
        }
    
    def _handle_explanation_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle student response to step-by-step explanation"""
        session['steps_completed'].append('explanation')

        # Ask for understanding check
        understanding_check = self._ask_understanding_check(session)
        return {
            'success': True,
            'session': session,
            'response': understanding_check
        }

    def _handle_understanding_check_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle response to understanding check question"""
        session['current_step'] = 'waiting_understanding_choice'

        # Ask for understanding check
        understanding_check = self._ask_understanding_check(session)
        return {
            'success': True,
            'session': session,
            'response': understanding_check
        }

    def _handle_understanding_choice_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle student's choice about understanding check"""
        student_input_lower = student_input.lower().strip()

        if student_input_lower in ['yes', 'y', 'sure', 'okay', 'ok', 'yeah']:
            # Student wants understanding check
            session['understanding_checked'] = True
            session['current_step'] = 'question_choice'

            # Offer question type choice
            question_choice_response = self._ask_question_type_choice(session)
            return {
                'success': True,
                'session': session,
                'response': question_choice_response
            }
        elif student_input_lower in ['no', 'n', 'not now', 'later', 'skip']:
            # Student doesn't want understanding check, suggest activity or end
            session['current_step'] = 'activity'
            session['understanding_checked'] = False

            activity_response = self._suggest_next_activity(session)
            return {
                'success': True,
                'session': session,
                'response': activity_response
            }
        else:
            # Unclear response, ask again
            understanding_check = self._ask_understanding_check(session)
            understanding_check['message'] = "I didn't understand. " + understanding_check['message']
            return {
                'success': True,
                'session': session,
                'response': understanding_check
            }

    def _ask_question_type_choice(self, session: Dict[str, Any]) -> Dict[str, Any]:
        """Ask student to choose between simple understanding or exam-type questions"""
        return {
            'type': 'question_type_choice',
            'content': "What type of questions would you like?\n\n1. **Simple understanding questions** - Easy questions to check basic understanding\n2. **Exam-type questions** - More challenging questions like in your tests",
            'message': "Great! Let's check your understanding with some questions.",
            'options': ['1', '2', 'simple', 'exam'],
            'next_step': 'question_choice'
        }

    def _handle_question_choice_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle student's choice of question type"""
        student_input_lower = student_input.lower().strip()

        if student_input_lower in ['1', 'simple', 'understanding', 'easy', 'basic']:
            # Simple understanding questions
            session['question_type'] = 'simple'
            session['current_step'] = 'interactive_question'

            # Generate simple question
            simple_question = self._generate_simple_question(session['content'])
            session['interactive_questions'].append(simple_question)

            return {
                'success': True,
                'session': session,
                'response': {
                    'type': 'interactive_question',
                    'content': simple_question.get('question', ''),
                    'question_data': simple_question,
                    'message': "Let's start with a simple question to check your understanding:",
                    'question_type': 'simple',
                    'next_step': 'interactive_question'
                }
            }

        elif student_input_lower in ['2', 'exam', 'exam-type', 'challenging', 'test', 'hard']:
            # Exam-type questions
            session['question_type'] = 'exam'
            session['current_step'] = 'interactive_question'

            # Generate exam-type question
            exam_question = self._generate_exam_question(session['content'])
            session['interactive_questions'].append(exam_question)

            return {
                'success': True,
                'session': session,
                'response': {
                    'type': 'interactive_question',
                    'content': exam_question.get('question', ''),
                    'question_data': exam_question,
                    'message': "Here's an exam-type question to challenge you:",
                    'question_type': 'exam',
                    'next_step': 'interactive_question'
                }
            }
        else:
            # Invalid choice, ask again
            question_choice_response = self._ask_question_type_choice(session)
            question_choice_response['message'] = "I didn't understand your choice. " + question_choice_response['message']
            return {
                'success': True,
                'session': session,
                'response': question_choice_response
            }

    def _generate_simple_question(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a simple understanding question"""
        # Use existing question generation but mark as simple
        question = self.cr.generate_interactive_question(content)
        question['type'] = 'simple_understanding'
        return question

    def _generate_exam_question(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Generate an exam-type question"""
        # For now, use the same generation but could be enhanced
        question = self.cr.generate_interactive_question(content)
        question['type'] = 'exam_type'
        return question

    def _handle_interactive_question_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle student's answer to interactive question"""
        session['steps_completed'].append('question')

        # Get the last question
        last_question = session['interactive_questions'][-1] if session['interactive_questions'] else None

        if not last_question:
            return self._handle_completion_response(session, student_input)

        # Ask if they want to see the answer
        return {
            'success': True,
            'session': session,
            'response': {
                'type': 'answer_check',
                'content': f"You answered: '{student_input}'\n\nDo you want me to show you the correct answer and explanation?",
                'student_answer': student_input,
                'question': last_question,
                'message': "Thanks for your answer!",
                'options': ['yes', 'no', 'show answer', 'explain'],
                'next_step': 'answer_reveal'
            }
        }

    def _handle_completion_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle student response in completion stage"""
        session['current_step'] = 'completed'
        session['steps_completed'].append('completion')

        completion_response = self._generate_completion_message(session)
        return {
            'success': True,
            'session': session,
            'response': completion_response
        }
    
    def _handle_activity_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle student response to activity suggestion"""
        session['current_step'] = 'question'
        session['steps_completed'].append('activity')
        
        # Check if student wants to do the activity
        if 'yes' in student_input.lower() or 'ok' in student_input.lower() or 'sure' in student_input.lower():
            return {
                'success': True,
                'session': session,
                'response': {
                    'type': 'activity_confirmation',
                    'content': "Great! Here's what you'll need and what to do:",
                    'activity': session['practical_activities'][0] if session['practical_activities'] else None,
                    'message': "Try this activity and let me know how it goes!",
                    'next_step': 'question'
                }
            }
        
        # Skip to question
        question_response = self._ask_interactive_question(session)
        return {
            'success': True,
            'session': session,
            'response': question_response
        }
    
    def _handle_question_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle student's answer to interactive question"""
        session['current_step'] = 'evaluation'
        session['steps_completed'].append('question')
        
        # Evaluate the answer
        last_question = session['interactive_questions'][-1] if session['interactive_questions'] else None
        content = session['content']
        
        evaluation = self.cr.evaluate_student_answer(
            last_question.get('question', '') if last_question else '',
            student_input,
            content
        )
        
        return {
            'success': True,
            'session': session,
            'response': {
                'type': 'evaluation',
                'content': evaluation['feedback'],
                'evaluation': evaluation,
                'message': "Here's how you did:",
                'next_step': 'completion'
            }
        }
    
    def _handle_evaluation_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle student response to evaluation"""
        session['current_step'] = 'completion'
        session['steps_completed'].append('evaluation')
        
        # Generate completion message
        completion_response = self._generate_completion_message(session)
        
        return {
            'success': True,
            'session': session,
            'response': completion_response
        }
    
    def _handle_general_response(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle general student input"""
        # Check if student is asking about out-of-syllabus content
        out_of_syllabus = self.cr.check_out_of_syllabus(session['grade'], student_input)
        
        if out_of_syllabus['is_out_of_syllabus']:
            return self._handle_out_of_syllabus_request(session, out_of_syllabus)
        
        # Check if it's a beyond-syllabus request
        if 'beyond' in student_input.lower() or 'advanced' in student_input.lower():
            return self._handle_beyond_syllabus_request(session, student_input)
        
        # Try to answer as a general question
        content = self.cr.retrieve_content_for_grade(session['grade'], student_input)
        if content['found_in_current_grade']:
            explanation = self.cr.generate_explanation(content, simple=True)
            return {
                'success': True,
                'session': session,
                'response': {
                    'type': 'general_answer',
                    'content': explanation,
                    'message': "Let me help you with that:",
                    'next_step': session['current_step']
                }
            }
        
        # Fallback to LLM (placeholder)
        return self._handle_llm_fallback(session, student_input)
    
    def _handle_out_of_syllabus_request(self, session: Dict[str, Any], out_of_syllabus_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle request for out-of-syllabus content"""
        higher_grade_content = out_of_syllabus_data['higher_grade_content']
        
        if not higher_grade_content:
            return {
                'success': True,
                'session': session,
                'response': {
                    'type': 'out_of_syllabus_none',
                    'content': "This topic isn't covered in the textbook content available.",
                    'message': "This topic is not covered in the available textbook materials. Would you like me to try to help you with a general explanation?",
                    'next_step': 'completion'
                }
            }
        
        # Present higher grade options
        options = []
        for higher_grade in higher_grade_content[:2]:  # Show top 2 options
            options.append(f"Grade {higher_grade['grade']}: {higher_grade['content']['concepts'][:3]}")
        
        return {
            'success': True,
            'session': session,
            'response': {
                'type': 'out_of_syllabus_options',
                'content': "This topic is covered in higher grades:",
                'options': options,
                'message': "This topic is covered in higher grades. Would you like me to explain it from a higher grade level?",
                'next_step': 'waiting_approval'
            }
        }
    
    def _handle_beyond_syllabus_request(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle explicit request for beyond-syllabus content"""
        return {
            'success': True,
            'session': session,
            'response': {
                'type': 'beyond_syllabus',
                'content': "I can provide some advanced information, but this goes beyond your grade level syllabus.",
                'message': "I can share some advanced concepts, but remember this is beyond your current grade level. Are you ready for this?",
                'next_step': 'beyond_approval'
            }
        }
    
    def _handle_llm_fallback(self, session: Dict[str, Any], student_input: str) -> Dict[str, Any]:
        """Handle fallback to LLM when knowledge base doesn't have answer"""
        return {
            'success': True,
            'session': session,
            'response': {
                'type': 'llm_fallback',
                'content': "I don't have specific information about this in the textbook content.",
                'message': "I'm using an AI assistant to help with this question. This answer is generated and not from your textbook:",
                'llm_content': f"[LLM would provide answer for: {student_input}]",
                'next_step': 'completion'
            }
        }
    
    def _suggest_next_activity(self, session: Dict[str, Any]) -> Dict[str, Any]:
        """Suggest the next activity in the teaching flow"""
        if session['practical_activities']:
            activity = session['practical_activities'][0]
            return {
                'type': 'activity_suggestion',
                'content': f"Let's try a practical activity to understand this better!",
                'activity': activity,
                'message': f"Here's a {activity.get('type', 'practical')} activity for {activity.get('title', 'this topic')}:",
                'next_step': 'activity'
            }
        
        # No activity available, ask a question
        return self._ask_interactive_question(session)
    
    def _ask_interactive_question(self, session: Dict[str, Any]) -> Dict[str, Any]:
        """Ask an interactive question"""
        if session['interactive_questions']:
            last_question = session['interactive_questions'][-1]
            return {
                'type': 'interactive_question',
                'content': last_question.get('question', ''),
                'question_data': last_question,
                'message': "Now let's check your understanding:",
                'next_step': 'question'
            }
        
        # Generate a new question
        content = session['content']
        new_question = self.cr.generate_interactive_question(content)
        session['interactive_questions'].append(new_question)
        
        return {
            'type': 'interactive_question',
            'content': new_question.get('question', ''),
            'question_data': new_question,
            'message': "Let me ask you a question to check your understanding:",
            'next_step': 'question'
        }
    
    def _generate_completion_message(self, session: Dict[str, Any]) -> Dict[str, Any]:
        """Generate completion message for the teaching session"""
        topic = session['topic']
        grade = session['grade']
        steps_completed = len(session['steps_completed'])
        
        completion_text = f"""
Great job learning about {topic} in Grade {grade}!

You've completed {steps_completed} learning steps:
{chr(10).join(f"- {step.replace('_', ' ').title()}" for step in session['steps_completed'])}

Would you like to:
1. Learn about another topic?
2. Try more activities for this topic?
3. Ask more questions about {topic}?
4. 📝 Create notes for this lesson?
        """.strip()
        
        return {
            'type': 'completion',
            'content': completion_text,
            'message': "Congratulations on completing this learning session!",
            'session_summary': {
                'topic': topic,
                'grade': grade,
                'steps_completed': steps_completed,
                'responses_count': len(session['student_responses']),
                'duration': datetime.now().isoformat()
            },
            'next_step': 'completed'
        }
    
    def _suggest_alternative_topics(self, grade: str) -> List[str]:
        """Suggest alternative topics for the grade"""
        lessons = self.kb.get_lessons_by_grade(grade)
        suggestions = []
        
        for lesson_data in lessons[:5]:  # Top 5 suggestions
            lesson_name = lesson_data.get('metadata', {}).get('lesson', '')
            if lesson_name:
                suggestions.append(lesson_name)
        
        return suggestions
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID"""
        import uuid
        return str(uuid.uuid4())[:8]
    
    def get_session_summary(self, session: Dict[str, Any]) -> Dict[str, Any]:
        """Get a summary of the teaching session"""
        return {
            'session_id': session.get('session_id'),
            'grade': session.get('grade'),
            'topic': session.get('topic'),
            'duration': session.get('started_at'),
            'steps_completed': session.get('steps_completed', []),
            'responses_count': len(session.get('student_responses', [])),
            'activities_suggested': len(session.get('practical_activities', [])),
            'questions_asked': len(session.get('interactive_questions', [])),
            'current_step': session.get('current_step')
        }

def main():
    """Test the teaching flow functionality"""
    kb = KnowledgeBase()
    tf = TeachingFlow(kb)
    
    # Test starting a session
    grade = "Grade 6"
    topic = "living organisms"
    
    print(f"Testing teaching session for Grade {grade}, Topic: {topic}")
    
    session_result = tf.start_teaching_session(grade, topic)
    print("Session started:", json.dumps(session_result, indent=2))
    
    if session_result['success']:
        session = session_result['session']
        
        # Simulate student response
        student_input = "I want to learn more"
        response = tf.continue_teaching_session(session, student_input)
        print("\nStudent response:", student_input)
        print("Bot response:", json.dumps(response, indent=2))

if __name__ == "__main__":
    main()

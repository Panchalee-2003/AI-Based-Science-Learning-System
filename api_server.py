"""
Sri Lankan Science Chatbot API Server
Provides RESTful API endpoints for teaching system
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime
import logging
import os
import re
from werkzeug.utils import secure_filename

# Import modules
from modules.knowledge_base import KnowledgeBase
from modules.content_retriever import ContentRetriever
from modules.teaching_flow import TeachingFlow
from modules.quiz_generator import QuizGenerator
from modules.model_paper_generator import ModelPaperGenerator
from modules.notes_manager import NotesManager
from modules.short_notes_manager import ShortNotesManager
from modules.database_manager import DatabaseManager
from modules.interaction_logger import InteractionLogger
from modules.performance_analyzer import PerformanceAnalyzer
from modules.retrainer import Retrainer
from modules.text_processor import TextProcessor
from modules.gemini_chat import GeminiChat

app = Flask(__name__, static_folder='frontend')
CORS(app)

# Initialize modules
kb = KnowledgeBase()
cr = ContentRetriever(kb)
tf = TeachingFlow(kb)
qg = QuizGenerator(kb)
mpg = ModelPaperGenerator(kb)
nm = NotesManager()
snm = ShortNotesManager()

# Initialize learning system modules
db_manager = DatabaseManager()
interaction_logger = InteractionLogger(db_manager)
performance_analyzer = PerformanceAnalyzer(db_manager)
retrainer = Retrainer(db_manager, performance_analyzer)

# Initialize Gemini Chat (API key can be set via environment or API)
gemini_chat = GeminiChat(kb)

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('logs/api_server.log'), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# ----------------------------
# Frontend Serving
# ----------------------------
@app.route('/', methods=['GET'])
def serve_frontend():
    """Serve frontend index.html"""
    try:
        return send_from_directory('frontend', 'index.html')
    except FileNotFoundError:
        return jsonify({'success': False, 'error': 'Frontend file not found'}), 404

# ----------------------------
# Health check
# ----------------------------
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat(), 'version': '1.0.0'})

# ----------------------------
# File Upload System
# ----------------------------
@app.route('/api/upload/txt', methods=['POST'])
def upload_txt_file():
    """Upload and automatically process a .txt file"""
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400

        # Check file extension
        if not file.filename or not file.filename.lower().endswith('.txt'):
            return jsonify({'success': False, 'error': 'Only .txt files are allowed'}), 400

        # Read file content directly
        content = file.read().decode('utf-8', errors='ignore')

        if not content.strip():
            return jsonify({'success': False, 'error': 'File is empty'}), 400

        # Process the content using TextProcessor
        processor = TextProcessor()

        # Create a temporary file-like object for processing
        import io
        temp_file = io.StringIO(content)
        temp_file.name = file.filename

        # Process the content
        processed_data = processor.process_file_from_content(content, file.filename)

        if not processed_data:
            return jsonify({'success': False, 'error': 'Failed to process file content'}), 400

        # Extract grade from processed data
        grade = processed_data.get('metadata', {}).get('grade', 'unknown')
        if grade == 'unknown':
            # Try to extract grade from filename or content
            grade_match = re.search(r'Grade (\d+)', file.filename, re.IGNORECASE)
            if grade_match:
                grade = f"Grade {grade_match.group(1)}"
                processed_data['metadata']['grade'] = grade
            else:
                grade = 'Grade Unknown'

        # Add to knowledge base
        if grade not in kb.knowledge_data:
            kb.knowledge_data[grade] = []

        kb.knowledge_data[grade].append(processed_data)
        kb.build_indexes()  # Rebuild search indexes

        # Save updated knowledge base
        kb.save_knowledge_base()

        logger.info(f"Successfully processed and added file: {file.filename} to grade {grade}")

        return jsonify({
            'success': True,
            'message': f'File "{file.filename}" processed and added successfully',
            'grade': grade,
            'lesson': processed_data.get('metadata', {}).get('lesson', 'Unknown'),
            'topics_count': len(processed_data.get('topics', [])),
            'activities_count': len(processed_data.get('practical_activities', [])),
            'word_count': processed_data.get('word_count', 0),
            'processed_at': datetime.now().isoformat()
        })

    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        return jsonify({'success': False, 'error': f'Upload failed: {str(e)}'}), 500

# ----------------------------
# Grades & Lessons
# ----------------------------
@app.route('/api/grades', methods=['GET'])
def get_grades():
    try:
        grades = kb.get_grades_available()
        return jsonify({'success': True, 'grades': grades, 'count': len(grades)})
    except Exception as e:
        logger.error(f"Error getting grades: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/lessons/<grade>', methods=['GET'])
def get_lessons(grade):
    try:
        lessons = kb.get_lessons_by_grade(grade)
        lesson_list = [{
            'title': l.get('metadata', {}).get('lesson', ''),
            'file_name': l.get('metadata', {}).get('source_file', ''),
            'topics_count': len(l.get('topics', [])),
            'activities_count': len(l.get('practical_activities', [])),
            'word_count': l.get('word_count', 0)
        } for l in lessons]

        return jsonify({'success': True, 'grade': grade, 'lessons': lesson_list, 'count': len(lesson_list)})
    except Exception as e:
        logger.error(f"Error getting lessons for grade {grade}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Search Content
# ----------------------------
@app.route('/api/search', methods=['POST'])
def search_content():
    try:
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({'success': False, 'error': 'Query is required'}), 400

        query = data['query']
        grade = data.get('grade')
        limit = data.get('limit', 10)
        results = kb.search_by_keyword(query, grade, limit)

        formatted_results = [{
            'lesson': r['file_data'].get('metadata', {}).get('lesson', ''),
            'grade': r['grade'],
            'relevance_score': r.get('relevance_score', 0),
            'topics_count': len(r['file_data'].get('topics', [])),
            'preview': _get_content_preview(r['file_data'])
        } for r in results]

        return jsonify({'success': True, 'query': query, 'grade': grade, 'results': formatted_results, 'count': len(formatted_results)})
    except Exception as e:
        logger.error(f"Error searching content: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Teaching Session
# ----------------------------
@app.route('/api/session/start', methods=['POST'])
def start_teaching_session():
    try:
        data = request.get_json()
        if not data or 'grade' not in data or 'topic' not in data:
            return jsonify({'success': False, 'error': 'Grade and topic are required'}), 400

        session_result = tf.start_teaching_session(data['grade'], data['topic'])
        if session_result['success']:
            return jsonify({'success': True, 'session': session_result['session']})
        return jsonify(session_result), 404
    except Exception as e:
        logger.error(f"Error starting session: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/session/continue', methods=['POST'])
def continue_teaching_session():
    try:
        data = request.get_json()
        if not data or 'session' not in data or 'input' not in data:
            return jsonify({'success': False, 'error': 'Session and input are required'}), 400

        response = tf.continue_teaching_session(data['session'], data['input'], data.get('input_type', 'answer'))
        return jsonify(response)
    except Exception as e:
        logger.error(f"Error continuing session: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Practical Activities
# ----------------------------
@app.route('/api/activities/<grade>', methods=['GET'])
def get_activities(grade):
    try:
        topic = request.args.get('topic')
        activities = cr.suggest_practical_activity(grade, topic)
        return jsonify({'success': True, 'grade': grade, 'topic': topic, 'activities': activities})
    except Exception as e:
        logger.error(f"Error getting activities: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Out of Syllabus Check
# ----------------------------
@app.route('/api/out-of-syllabus', methods=['POST'])
def check_out_of_syllabus():
    try:
        data = request.get_json()
        if not data or 'grade' not in data or 'question' not in data:
            return jsonify({'success': False, 'error': 'Grade and question are required'}), 400

        result = cr.check_out_of_syllabus(data['grade'], data['question'])
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        logger.error(f"Error checking out of syllabus: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Statistics & Lesson Summary
# ----------------------------
@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    try:
        stats = kb.get_statistics()
        return jsonify({'success': True, 'statistics': stats, 'timestamp': datetime.now().isoformat()})
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/lesson/summary', methods=['POST'])
def get_lesson_summary():
    try:
        data = request.get_json()
        if not data or 'grade' not in data or 'lesson' not in data:
            return jsonify({'success': False, 'error': 'Grade and lesson are required'}), 400

        summary = kb.get_lesson_summary(data['grade'], data['lesson'])
        if summary:
            return jsonify({'success': True, 'summary': summary})
        return jsonify({'success': False, 'error': 'Lesson not found'}), 404
    except Exception as e:
        logger.error(f"Error getting lesson summary: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Quiz System
# ----------------------------
@app.route('/api/quiz/generate', methods=['POST'])
def generate_quiz():
    """Generate a quiz for a specific grade and lesson"""
    try:
        data = request.get_json()
        if not data or 'grade' not in data or 'lesson' not in data:
            return jsonify({'success': False, 'error': 'Grade and lesson are required'}), 400

        grade = data['grade']
        lesson_file = data['lesson']
        num_questions = data.get('num_questions', 10)

        # Extract lesson name from filename
        lesson_name = lesson_file.replace('.txt', '')
        
        # Try to find quiz file in quiz folder
        quiz_path = os.path.join('data_input_processed', grade, 'quiz')
        
        questions = []
        
        if os.path.exists(quiz_path):
            # Find matching quiz file
            for filename in os.listdir(quiz_path):
                if filename.endswith('.txt'):
                    base_name = filename.replace(' quiz.txt', '').replace('.txt', '')
                    if lesson_name in base_name or base_name in lesson_name:
                        file_path = os.path.join(quiz_path, filename)
                        questions = parse_quiz_file(file_path)
                        break
        
        if questions:
            # Limit questions if needed
            if len(questions) > num_questions:
                import random
                questions = random.sample(questions, num_questions)
            
            return jsonify({
                'success': True,
                'quiz': {
                    'id': f"quiz_{grade}_{lesson_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'grade': grade,
                    'lesson': lesson_name,
                    'questions': questions,
                    'total_questions': len(questions),
                    'current_question': 0,
                    'score': 0,
                    'answers': [],
                    'started_at': datetime.now().isoformat()
                }
            })
        else:
            # Fallback to dynamic generation if no quiz file found
            quiz_result = qg.generate_quiz_questions(grade, lesson_name, num_questions)
            if quiz_result['success']:
                return jsonify({
                    'success': True,
                    'quiz': {
                        'id': f"quiz_{grade}_{lesson_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        'grade': grade,
                        'lesson': lesson_name,
                        'questions': quiz_result['questions'],
                        'total_questions': quiz_result['total_questions'],
                        'current_question': 0,
                        'score': 0,
                        'answers': [],
                        'started_at': datetime.now().isoformat()
                    }
                })
            return jsonify({'success': False, 'error': f'No quiz found for lesson: {lesson_name}'}), 404
    except Exception as e:
        logger.error(f"Error generating quiz: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


def parse_quiz_file(file_path):
    """Parse quiz file and extract questions"""
    questions = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Split by question numbers (1., 2., etc.)
        question_blocks = re.split(r'\n\d+\.\s+', content)
        
        for block in question_blocks[1:]:  # Skip first empty/header block
            lines = block.strip().split('\n')
            if len(lines) < 5:
                continue
            
            question_text = lines[0].strip()
            options = []
            correct_answer = None
            explanation = ""
            
            for line in lines[1:]:
                line = line.strip()
                if line.startswith('A)'):
                    options.append(line[2:].strip())
                elif line.startswith('B)'):
                    options.append(line[2:].strip())
                elif line.startswith('C)'):
                    options.append(line[2:].strip())
                elif line.startswith('D)'):
                    options.append(line[2:].strip())
                elif line.startswith('Correct Answer:'):
                    answer_letter = line.replace('Correct Answer:', '').strip()
                    correct_answer = answer_letter
                elif line.startswith('Explanation:'):
                    explanation = line.replace('Explanation:', '').strip()
            
            if question_text and len(options) >= 4 and correct_answer:
                questions.append({
                    'question': question_text,
                    'options': options[:4],
                    'correct_answer': correct_answer,
                    'explanation': explanation,
                    'type': 'multiple_choice'
                })
    except Exception as e:
        logger.error(f"Error parsing quiz file {file_path}: {str(e)}")
    
    return questions

@app.route('/api/quiz/evaluate', methods=['POST'])
def evaluate_quiz_answer():
    """Evaluate a student's answer to a quiz question"""
    try:
        data = request.get_json()
        if not data or 'question' not in data or 'answer' not in data:
            return jsonify({'success': False, 'error': 'Question and answer are required'}), 400

        question = data['question']
        user_answer = data['answer']
        student_id = data.get('student_id', 'anonymous')
        grade = data.get('grade')
        lesson = data.get('lesson')
        topic = data.get('topic')
        time_spent = data.get('time_spent')

        evaluation = qg.evaluate_answer(question, user_answer)

        # Log the interaction
        interaction_logger.log_quiz_attempt(
            student_id=student_id,
            grade=grade,
            lesson=lesson,
            topic=topic,
            question=question,
            answer=user_answer,
            is_correct=evaluation.get('correct', False),
            time_spent=time_spent,
            misconception_detected=evaluation.get('misconception_detected', False),
            misconception_type=evaluation.get('misconception_type')
        )

        return jsonify({'success': True, 'evaluation': evaluation})
    except Exception as e:
        logger.error(f"Error evaluating quiz answer: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Model Paper System
# ----------------------------
@app.route('/api/model-paper/generate', methods=['POST'])
def generate_model_paper():
    """Generate a model paper for a specific grade and lesson"""
    try:
        data = request.get_json()
        if not data or 'grade' not in data or 'lesson' not in data:
            return jsonify({'success': False, 'error': 'Grade and lesson are required'}), 400

        grade = data['grade']
        lesson_file = data['lesson']
        paper_type = data.get('paper_type', 'standard')

        # Extract lesson name from filename
        lesson_name = lesson_file.replace('.txt', '')
        
        # Try to find model paper file
        model_paper_path = os.path.join('data_input_processed', grade, 'model papers')
        
        if os.path.exists(model_paper_path):
            # Find matching model paper file
            for filename in os.listdir(model_paper_path):
                if filename.endswith('.txt'):
                    base_name = filename.replace('_Model_Paper.txt', '').replace('.txt', '')
                    if lesson_name in base_name or base_name in lesson_name:
                        file_path = os.path.join(model_paper_path, filename)
                        paper_data = parse_model_paper_file(file_path, grade, lesson_name)
                        if paper_data:
                            return jsonify({
                                'success': True,
                                'paper': paper_data,
                                'id': f"paper_{grade}_{lesson_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                                'grade': grade,
                                'lesson': lesson_name,
                                'paper_type': paper_type,
                                'generated_at': datetime.now().isoformat()
                            })
        
        # Fallback to dynamic generation
        paper_result = mpg.generate_model_paper(grade, lesson_name, paper_type)

        if paper_result['success']:
            return jsonify({
                'success': True,
                'paper': paper_result['paper'],
                'id': f"paper_{grade}_{lesson_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'grade': grade,
                'lesson': lesson_name,
                'paper_type': paper_type,
                'generated_at': paper_result['generated_at']
            })
        else:
            return jsonify({'success': False, 'error': paper_result['message']}), 404
    except Exception as e:
        logger.error(f"Error generating model paper: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


def parse_model_paper_file(file_path, grade, lesson):
    """Parse model paper file and extract questions with answers"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        paper_data = {
            'title': f'{grade} - {lesson} Model Paper',
            'grade': grade,
            'lesson': lesson,
            'time_limit': '2 hours',
            'total_marks': 100,
            'sections': []
        }
        
        # Parse Section A: MCQs
        mcq_section = {'title': 'Multiple Choice Questions', 'type': 'mcq', 'questions': [], 'marks_per_question': 2}
        
        # Extract MCQ questions
        mcq_pattern = r'(\d+)\.\s+(.+?)\n\s*A\)\s*(.+?)\n\s*B\)\s*(.+?)\n\s*C\)\s*(.+?)\n\s*D\)\s*(.+?)(?=\n\d+\.|ANSWERS|$)'
        mcq_matches = re.findall(mcq_pattern, content, re.DOTALL)
        
        # Extract MCQ answers
        mcq_answers = {}
        answer_section = re.search(r'ANSWERS - SECTION A:(.*?)(?=SECTION B|$)', content, re.DOTALL)
        if answer_section:
            answer_pattern = r'(\d+)\.\s*([A-D])\)'
            for match in re.findall(answer_pattern, answer_section.group(1)):
                mcq_answers[int(match[0])] = match[1]
        
        for match in mcq_matches[:5]:  # Limit to 5 MCQs
            q_num = int(match[0])
            mcq_section['questions'].append({
                'number': q_num,
                'question': match[1].strip(),
                'options': [match[2].strip(), match[3].strip(), match[4].strip(), match[5].strip()],
                'correct_answer': mcq_answers.get(q_num, 'A'),
                'type': 'mcq'
            })
        
        if mcq_section['questions']:
            paper_data['sections'].append(mcq_section)
        
        # Parse Section B: Short Answer
        short_section = {'title': 'Short Answer Questions', 'type': 'short_answer', 'questions': [], 'marks_per_question': 5}
        
        section_b = re.search(r'SECTION B: SHORT ANSWER.*?(?=ANSWERS - SECTION B|SECTION C)', content, re.DOTALL)
        if section_b:
            q_pattern = r'(\d+)\.\s+(.+?)(?=\n\d+\.|$)'
            for match in re.findall(q_pattern, section_b.group()):
                short_section['questions'].append({
                    'number': int(match[0]),
                    'question': match[1].strip(),
                    'type': 'short_answer',
                    'sample_answer': 'This lesson focuses on important scientific concepts.'
                })
        
        if short_section['questions']:
            paper_data['sections'].append(short_section)
        
        return paper_data
        
    except Exception as e:
        logger.error(f"Error parsing model paper {file_path}: {str(e)}")
        return None

@app.route('/api/model-paper/types', methods=['GET'])
def get_paper_types():
    """Get available model paper types"""
    try:
        paper_types = {
            'standard': {
                'name': 'Standard Model Paper',
                'description': 'Balanced paper with MCQs, short answers, and essays',
                'duration': '2 hours',
                'difficulty': 'Medium'
            },
            'advanced': {
                'name': 'Advanced Model Paper',
                'description': 'Challenging paper with structured questions and essays',
                'duration': '2.5 hours',
                'difficulty': 'High'
            },
            'revision': {
                'name': 'Revision Paper',
                'description': 'Quick revision paper with mixed question types',
                'duration': '1.5 hours',
                'difficulty': 'Medium'
            }
        }
        return jsonify({'success': True, 'paper_types': paper_types})
    except Exception as e:
        logger.error(f"Error getting paper types: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Notes System
# ----------------------------
@app.route('/api/notes/create', methods=['POST'])
def create_note():
    """Create a new note"""
    try:
        data = request.get_json()
        if not data or 'grade' not in data or 'lesson' not in data or 'topic' not in data or 'content' not in data:
            return jsonify({'success': False, 'error': 'Grade, lesson, topic, and content are required'}), 400

        result = nm.create_note(
            grade=data['grade'],
            lesson=data['lesson'],
            topic=data['topic'],
            content=data['content'],
            student_id=data.get('student_id')
        )
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating note: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notes/lesson/<grade>/<lesson>', methods=['GET'])
def get_notes_by_lesson(grade, lesson):
    """Get all notes for a specific lesson"""
    try:
        student_id = request.args.get('student_id')
        result = nm.get_notes_by_lesson(grade, lesson, student_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting notes for lesson {lesson}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notes/topic/<grade>/<topic>', methods=['GET'])
def get_notes_by_topic(grade, topic):
    """Get all notes for a specific topic"""
    try:
        student_id = request.args.get('student_id')
        result = nm.get_notes_by_topic(grade, topic, student_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting notes for topic {topic}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notes/all', methods=['GET'])
def get_all_notes():
    """Get all notes, optionally filtered by grade"""
    try:
        grade = request.args.get('grade')
        student_id = request.args.get('student_id')
        result = nm.get_all_notes(grade, student_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting all notes: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notes/update/<note_id>', methods=['PUT'])
def update_note(note_id):
    """Update an existing note"""
    try:
        data = request.get_json()
        if not data or 'content' not in data:
            return jsonify({'success': False, 'error': 'Content is required'}), 400

        result = nm.update_note(note_id, data['content'], data.get('student_id'))
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error updating note {note_id}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notes/delete/<note_id>', methods=['DELETE'])
def delete_note(note_id):
    """Delete a note"""
    try:
        student_id = request.args.get('student_id')
        result = nm.delete_note(note_id, student_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting note {note_id}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notes/tag/<note_id>', methods=['POST'])
def add_note_tag(note_id):
    """Add a tag to a note"""
    try:
        data = request.get_json()
        if not data or 'tag' not in data:
            return jsonify({'success': False, 'error': 'Tag is required'}), 400

        result = nm.add_tag_to_note(note_id, data['tag'], data.get('student_id'))
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error adding tag to note {note_id}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notes/tag/<note_id>/<tag>', methods=['DELETE'])
def remove_note_tag(note_id, tag):
    """Remove a tag from a note"""
    try:
        student_id = request.args.get('student_id')
        result = nm.remove_tag_from_note(note_id, tag, student_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error removing tag from note {note_id}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notes/statistics', methods=['GET'])
def get_notes_statistics():
    """Get notes statistics"""
    try:
        result = nm.get_note_statistics()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting notes statistics: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Short Notes System (Educational Short Notes)
# ----------------------------
@app.route('/api/short-notes/grades', methods=['GET'])
def get_short_notes_grades():
    """Get all grades that have short notes"""
    try:
        grades = snm.get_all_grades()
        return jsonify({'success': True, 'grades': grades})
    except Exception as e:
        logger.error(f"Error getting short notes grades: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/short-notes/lessons/<grade>', methods=['GET'])
def get_short_notes_lessons(grade):
    """Get all lessons with short notes for a grade"""
    try:
        lessons = snm.get_lessons_by_grade(grade)
        return jsonify({'success': True, 'grade': grade, 'lessons': lessons})
    except Exception as e:
        logger.error(f"Error getting short notes lessons: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/short-notes/<grade>', methods=['GET'])
def get_short_notes_by_grade(grade):
    """Get all short notes for a specific grade"""
    try:
        notes = snm.get_short_notes_by_grade(grade)
        notes_list = [{'lesson': lesson, **data} for lesson, data in notes.items()]
        return jsonify({'success': True, 'grade': grade, 'notes': notes_list, 'count': len(notes_list)})
    except Exception as e:
        logger.error(f"Error getting short notes for grade {grade}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/short-notes/<grade>/<lesson>', methods=['GET'])
def get_short_note(grade, lesson):
    """Get a specific short note by grade and lesson"""
    try:
        note = snm.get_short_note_by_grade_lesson(grade, lesson)
        if note:
            return jsonify({'success': True, 'grade': grade, 'lesson': lesson, 'note': note})
        return jsonify({'success': False, 'error': 'Short note not found'}), 404
    except Exception as e:
        logger.error(f"Error getting short note: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/short-notes/search', methods=['POST'])
def search_short_notes():
    """Search short notes"""
    try:
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({'success': False, 'error': 'Query is required'}), 400
        
        results = snm.search_short_notes(data['query'], data.get('limit', 10))
        return jsonify({'success': True, 'results': results})
    except Exception as e:
        logger.error(f"Error searching short notes: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/short-notes/generate', methods=['POST'])
def generate_short_notes():
    """Generate/retrieve short notes for a specific grade and lesson"""
    try:
        data = request.get_json()
        if not data or 'grade' not in data or 'lesson' not in data:
            return jsonify({'success': False, 'error': 'Grade and lesson are required'}), 400

        grade = data['grade']
        lesson_file = data['lesson']
        
        # Extract lesson name from filename (remove extension and number prefix)
        lesson_name = lesson_file.replace('.txt', '')
        # Try to find matching short notes file
        short_notes_path = os.path.join('data_input_processed', grade, 'short notes')
        
        if not os.path.exists(short_notes_path):
            return jsonify({'success': False, 'error': f'Short notes folder not found for {grade}'}), 404
        
        # Find matching short notes file
        content = None
        matched_lesson = None
        
        for filename in os.listdir(short_notes_path):
            if filename.endswith('.txt'):
                # Check if lesson name matches (flexible matching)
                base_name = filename.replace(' - Short Notes.txt', '').replace('.txt', '')
                if lesson_name in base_name or base_name in lesson_name:
                    file_path = os.path.join(short_notes_path, filename)
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    matched_lesson = base_name
                    break
        
        if content:
            # Convert markdown-style content to HTML for display
            html_content = content.replace('\n', '<br>').replace('# ', '<h2>').replace('## ', '<h3>').replace('### ', '<h4>')
            return jsonify({
                'success': True,
                'grade': grade,
                'lesson': matched_lesson or lesson_name,
                'content': html_content
            })
        else:
            return jsonify({'success': False, 'error': f'Short notes not found for lesson: {lesson_name}'}), 404
            
    except Exception as e:
        logger.error(f"Error generating short notes: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Learning Analytics System
# ----------------------------
@app.route('/api/analytics/student/<student_id>', methods=['GET'])
def get_student_analytics(student_id):
    """Get performance analytics for a specific student"""
    try:
        time_window = int(request.args.get('days', 30))
        analytics = performance_analyzer.analyze_student_performance(student_id, time_window)
        return jsonify({'success': True, 'analytics': analytics})
    except Exception as e:
        logger.error(f"Error getting student analytics: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/analytics/topic', methods=['GET'])
def get_topic_analytics():
    """Get topic performance analytics"""
    try:
        grade = request.args.get('grade')
        lesson = request.args.get('lesson')
        analytics = performance_analyzer.analyze_topic_performance_aggregate(grade, lesson)
        return jsonify({'success': True, 'analytics': analytics})
    except Exception as e:
        logger.error(f"Error getting topic analytics: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/analytics/insights', methods=['GET'])
def get_system_insights():
    """Get comprehensive system performance insights"""
    try:
        grade = request.args.get('grade')
        insights = performance_analyzer.get_performance_insights(grade)
        return jsonify({'success': True, 'insights': insights})
    except Exception as e:
        logger.error(f"Error getting system insights: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Retraining System
# ----------------------------
@app.route('/api/retraining/check', methods=['GET'])
def check_retraining_status():
    """Check if retraining is needed"""
    try:
        min_interactions = int(request.args.get('min_interactions', 1000))
        days_since_last = int(request.args.get('days_since_last', 30))

        status = retrainer.check_retraining_needed(min_interactions, days_since_last)
        return jsonify({'success': True, 'retraining_check': status})
    except Exception as e:
        logger.error(f"Error checking retraining status: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/retraining/run', methods=['POST'])
def trigger_retraining():
    """Trigger model retraining"""
    try:
        data = request.get_json() or {}
        days_back = data.get('days_back', 90)
        retraining_type = data.get('type', 'incremental')

        # Collect training data
        training_data = retrainer.collect_training_data(days_back)

        if 'error' in training_data:
            return jsonify({'success': False, 'error': training_data['error']}), 400

        # Perform retraining
        result = retrainer.retrain_model(training_data, retraining_type)

        return jsonify({'success': True, 'retraining_result': result})
    except Exception as e:
        logger.error(f"Error triggering retraining: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/retraining/history', methods=['GET'])
def get_retraining_history():
    """Get retraining history"""
    try:
        history = retrainer.get_retraining_history()
        return jsonify({'success': True, 'history': history})
    except Exception as e:
        logger.error(f"Error getting retraining history: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/retraining/schedule', methods=['POST'])
def schedule_retraining():
    """Schedule periodic retraining"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'Schedule configuration required'}), 400

        retrainer.schedule_retraining(data)
        return jsonify({'success': True, 'message': 'Retraining scheduled successfully'})
    except Exception as e:
        logger.error(f"Error scheduling retraining: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Adaptive Learning Features
# ----------------------------
@app.route('/api/adaptive/difficulty', methods=['POST'])
def get_adaptive_difficulty():
    """Get adaptive difficulty recommendation for a student"""
    try:
        data = request.get_json()
        if not data or 'student_id' not in data:
            return jsonify({'success': False, 'error': 'Student ID required'}), 400

        student_id = data['student_id']
        grade = data.get('grade')
        lesson = data.get('lesson')

        # Get student performance
        performance = performance_analyzer.analyze_student_performance(student_id)

        if 'error' in performance:
            return jsonify({'success': False, 'error': performance['error']}), 404

        # Determine adaptive difficulty
        accuracy = performance.get('overall_accuracy', 50)
        weak_topics_count = len(performance.get('weak_topics', []))

        if accuracy > 80 and weak_topics_count == 0:
            difficulty = 'advanced'
            recommendation = 'Challenge with higher difficulty questions'
        elif accuracy > 60:
            difficulty = 'medium'
            recommendation = 'Continue with current difficulty, focus on weak topics'
        else:
            difficulty = 'basic'
            recommendation = 'Use simpler questions and additional explanations'

        return jsonify({
            'success': True,
            'adaptive_difficulty': {
                'recommended_difficulty': difficulty,
                'student_accuracy': accuracy,
                'weak_topics_count': weak_topics_count,
                'recommendation': recommendation
            }
        })
    except Exception as e:
        logger.error(f"Error getting adaptive difficulty: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/adaptive/recommendations/<student_id>', methods=['GET'])
def get_personalized_recommendations(student_id):
    """Get personalized learning recommendations"""
    try:
        performance = performance_analyzer.analyze_student_performance(student_id)

        if 'error' in performance:
            return jsonify({'success': False, 'error': performance['error']}), 404

        recommendations = performance.get('recommendations', [])

        # Add system-wide recommendations
        system_insights = performance_analyzer.get_performance_insights()
        if 'insights' in system_insights and 'recommendations' in system_insights['insights']:
            recommendations.extend(system_insights['insights']['recommendations'])

        return jsonify({
            'success': True,
            'student_id': student_id,
            'recommendations': list(set(recommendations))  # Remove duplicates
        })
    except Exception as e:
        logger.error(f"Error getting personalized recommendations: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Chat System (Gemini Integration)
# ----------------------------
@app.route('/api/chat', methods=['POST'])
def chat():
    """Process a chat message and return answer (lesson optional)"""
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'success': False, 'error': 'Message is required'}), 400

        message = data['message']
        grade = data.get('grade')
        lesson = data.get('lesson')  # Optional lesson parameter

        # Use Gemini Chat to process the question
        result = gemini_chat.chat(message, grade, lesson)

        response_data = {
            'success': True,
            'response': {
                'content': result.get('answer', ''),
                'found_in_system': result.get('found_in_system', False),
                'sources': result.get('sources', [])
            }
        }

        # Add lesson info if provided
        if lesson and lesson.strip():
            response_data['response']['lesson_restricted'] = True
            response_data['response']['selected_lesson'] = lesson
        else:
            response_data['response']['lesson_restricted'] = False

        return jsonify(response_data)
    except Exception as e:
        logger.error(f"Error in chat: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/chat/set-api-key', methods=['POST'])
def set_gemini_api_key():
    """Set or update the Gemini API key"""
    try:
        data = request.get_json()
        if not data or 'api_key' not in data:
            return jsonify({'success': False, 'error': 'API key is required'}), 400

        api_key = data['api_key']
        gemini_chat.set_api_key(api_key)
        
        return jsonify({
            'success': True,
            'message': 'Gemini API key updated successfully',
            'gemini_available': gemini_chat.model is not None
        })
    except Exception as e:
        logger.error(f"Error setting API key: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/chat/status', methods=['GET'])
def chat_status():
    """Get chat system status"""
    try:
        return jsonify({
            'success': True,
            'gemini_available': gemini_chat.model is not None,
            'has_api_key': bool(gemini_chat.api_key),
            'mode': 'gemini' if gemini_chat.model else 'basic'
        })
    except Exception as e:
        logger.error(f"Error getting chat status: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ----------------------------
# Helper Functions
# ----------------------------
def _get_content_preview(file_data, max_length=200):
    content = file_data.get('full_content', '')
    return content if len(content) <= max_length else content[:max_length] + '...'

# ----------------------------
# Static File Routes
# ----------------------------
@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files from frontend directory"""
    return send_from_directory('frontend', filename)

# ----------------------------
# Error Handlers
# ----------------------------
@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Endpoint not found', 'message': 'Requested API endpoint does not exist'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error', 'message': 'Something went wrong on server'}), 500

# ----------------------------
# Main Entry
# ----------------------------
if __name__ == '__main__':
    print("Starting Sri Lankan Science Chatbot API Server...")
    print("Server running on http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)

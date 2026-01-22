"""
Database Manager Module
Handles database connections and schema for the learning system
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import logging
import os

Base = declarative_base()

class Student(Base):
    """Student table"""
    __tablename__ = 'students'

    id = Column(Integer, primary_key=True)
    student_id = Column(String(50), unique=True, nullable=False)
    grade = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    interactions = relationship("Interaction", back_populates="student")
    quiz_sessions = relationship("QuizSession", back_populates="student")

class Interaction(Base):
    """Student interaction log"""
    __tablename__ = 'interactions'

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    interaction_type = Column(String(50), nullable=False)  # 'question', 'quiz_answer', 'note', 'search'
    grade = Column(String(20))
    lesson = Column(String(200))
    topic = Column(String(200))
    question = Column(Text)
    answer = Column(Text)
    is_correct = Column(Boolean)
    time_spent = Column(Float)  # in seconds
    difficulty_level = Column(String(20))  # 'easy', 'medium', 'hard'
    misconception_detected = Column(Boolean, default=False)
    misconception_type = Column(String(100))
    feedback = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Relationships
    student = relationship("Student", back_populates="interactions")

class QuizSession(Base):
    """Quiz session tracking"""
    __tablename__ = 'quiz_sessions'

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    quiz_id = Column(String(100), nullable=False)
    grade = Column(String(20))
    lesson = Column(String(200))
    total_questions = Column(Integer)
    correct_answers = Column(Integer)
    incorrect_answers = Column(Integer)
    time_taken = Column(Float)  # in seconds
    score_percentage = Column(Float)
    difficulty_adapted = Column(Boolean, default=False)
    completed_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    student = relationship("Student", back_populates="quiz_sessions")
    answers = relationship("QuizAnswer", back_populates="quiz_session")

class QuizAnswer(Base):
    """Individual quiz answers"""
    __tablename__ = 'quiz_answers'

    id = Column(Integer, primary_key=True)
    quiz_session_id = Column(Integer, ForeignKey('quiz_sessions.id'), nullable=False)
    question_number = Column(Integer)
    question = Column(Text)
    student_answer = Column(Text)
    correct_answer = Column(Text)
    is_correct = Column(Boolean)
    time_taken = Column(Float)  # in seconds
    hints_used = Column(Integer, default=0)
    misconception_detected = Column(Boolean, default=False)
    misconception_type = Column(String(100))

    # Relationships
    quiz_session = relationship("QuizSession", back_populates="answers")

class TopicPerformance(Base):
    """Aggregated performance data per topic"""
    __tablename__ = 'topic_performance'

    id = Column(Integer, primary_key=True)
    grade = Column(String(20), nullable=False)
    lesson = Column(String(200), nullable=False)
    topic = Column(String(200), nullable=False)
    total_attempts = Column(Integer, default=0)
    correct_attempts = Column(Integer, default=0)
    average_time = Column(Float)
    common_misconceptions = Column(JSON)  # List of misconception types and counts
    difficulty_level = Column(Float)  # 0-1 scale
    last_updated = Column(DateTime, default=datetime.utcnow)

    __table_args__ = {'sqlite_autoincrement': True}

class RetrainingLog(Base):
    """Log of retraining sessions"""
    __tablename__ = 'retraining_logs'

    id = Column(Integer, primary_key=True)
    retraining_type = Column(String(50))  # 'full', 'incremental', 'topic_specific'
    triggered_by = Column(String(100))  # 'scheduled', 'performance_drop', 'new_data'
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime)
    status = Column(String(20))  # 'running', 'completed', 'failed'
    metrics_before = Column(JSON)
    metrics_after = Column(JSON)
    notes = Column(Text)

class DatabaseManager:
    def __init__(self, db_path: str = "database/learning_system.db"):
        self.db_path = db_path
        self.engine = None
        self.SessionLocal = None
        self.setup_logging()
        self.initialize_database()

    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.FileHandler('logs/database_manager.log'), logging.StreamHandler()]
        )
        self.logger = logging.getLogger(__name__)

    def initialize_database(self):
        """Initialize database and create tables"""
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            self.engine = create_engine(f'sqlite:///{self.db_path}', echo=False)
            Base.metadata.create_all(bind=self.engine)
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            self.logger.info(f"Database initialized at {self.db_path}")
        except Exception as e:
            self.logger.error(f"Error initializing database: {str(e)}")
            raise

    def get_session(self):
        """Get database session"""
        return self.SessionLocal()

    def get_or_create_student(self, student_id: str, grade: str = None):
        """Get or create student record"""
        session = self.get_session()
        try:
            student = session.query(Student).filter(Student.student_id == student_id).first()
            if not student:
                student = Student(student_id=student_id, grade=grade)
                session.add(student)
                session.commit()
                session.refresh(student)
                self.logger.info(f"Created new student: {student_id}")
            return student
        except Exception as e:
            session.rollback()
            self.logger.error(f"Error getting/creating student: {str(e)}")
            raise
        finally:
            session.close()

    def log_interaction(self, student_id: str, interaction_data: dict):
        """Log a student interaction"""
        session = self.get_session()
        try:
            student = self.get_or_create_student(student_id, interaction_data.get('grade'))

            interaction = Interaction(
                student_id=student.id,
                interaction_type=interaction_data['type'],
                grade=interaction_data.get('grade'),
                lesson=interaction_data.get('lesson'),
                topic=interaction_data.get('topic'),
                question=interaction_data.get('question'),
                answer=interaction_data.get('answer'),
                is_correct=interaction_data.get('is_correct'),
                time_spent=interaction_data.get('time_spent'),
                difficulty_level=interaction_data.get('difficulty_level'),
                misconception_detected=interaction_data.get('misconception_detected', False),
                misconception_type=interaction_data.get('misconception_type'),
                feedback=interaction_data.get('feedback')
            )

            session.add(interaction)
            session.commit()
            self.logger.info(f"Logged interaction for student {student_id}: {interaction_data['type']}")
        except Exception as e:
            session.rollback()
            self.logger.error(f"Error logging interaction: {str(e)}")
            raise
        finally:
            session.close()

    def log_quiz_session(self, student_id: str, quiz_data: dict):
        """Log a complete quiz session"""
        session = self.get_session()
        try:
            student = self.get_or_create_student(student_id, quiz_data.get('grade'))

            quiz_session = QuizSession(
                student_id=student.id,
                quiz_id=quiz_data['quiz_id'],
                grade=quiz_data.get('grade'),
                lesson=quiz_data.get('lesson'),
                total_questions=quiz_data['total_questions'],
                correct_answers=quiz_data['correct_answers'],
                incorrect_answers=quiz_data['incorrect_answers'],
                time_taken=quiz_data['time_taken'],
                score_percentage=quiz_data['score_percentage'],
                difficulty_adapted=quiz_data.get('difficulty_adapted', False)
            )

            session.add(quiz_session)
            session.commit()

            # Log individual answers
            for answer_data in quiz_data.get('answers', []):
                quiz_answer = QuizAnswer(
                    quiz_session_id=quiz_session.id,
                    question_number=answer_data['question_number'],
                    question=answer_data['question'],
                    student_answer=answer_data['student_answer'],
                    correct_answer=answer_data['correct_answer'],
                    is_correct=answer_data['is_correct'],
                    time_taken=answer_data.get('time_taken', 0),
                    hints_used=answer_data.get('hints_used', 0),
                    misconception_detected=answer_data.get('misconception_detected', False),
                    misconception_type=answer_data.get('misconception_type')
                )
                session.add(quiz_answer)

            session.commit()
            self.logger.info(f"Logged quiz session for student {student_id}: {quiz_data['quiz_id']}")
        except Exception as e:
            session.rollback()
            self.logger.error(f"Error logging quiz session: {str(e)}")
            raise
        finally:
            session.close()

    def get_student_performance(self, student_id: str, grade: str = None, lesson: str = None):
        """Get performance statistics for a student"""
        session = self.get_session()
        try:
            query = session.query(Interaction).join(Student).filter(Student.student_id == student_id)

            if grade:
                query = query.filter(Interaction.grade == grade)
            if lesson:
                query = query.filter(Interaction.lesson == lesson)

            interactions = query.all()

            total_interactions = len(interactions)
            correct_answers = sum(1 for i in interactions if i.is_correct)
            average_time = sum(i.time_spent for i in interactions if i.time_spent) / len([i for i in interactions if i.time_spent]) if any(i.time_spent for i in interactions) else 0

            misconceptions = [i.misconception_type for i in interactions if i.misconception_detected]

            return {
                'total_interactions': total_interactions,
                'correct_percentage': (correct_answers / total_interactions * 100) if total_interactions > 0 else 0,
                'average_time': average_time,
                'common_misconceptions': misconceptions,
                'grade': grade,
                'lesson': lesson
            }
        except Exception as e:
            self.logger.error(f"Error getting student performance: {str(e)}")
            raise
        finally:
            session.close()

    def get_topic_performance(self, grade: str, lesson: str, topic: str = None):
        """Get performance data for a topic"""
        session = self.get_session()
        try:
            query = session.query(TopicPerformance).filter(
                TopicPerformance.grade == grade,
                TopicPerformance.lesson == lesson
            )

            if topic:
                query = query.filter(TopicPerformance.topic == topic)

            performances = query.all()
            return [p.__dict__ for p in performances]
        except Exception as e:
            self.logger.error(f"Error getting topic performance: {str(e)}")
            raise
        finally:
            session.close()

    def update_topic_performance(self, grade: str, lesson: str, topic: str, performance_data: dict):
        """Update or create topic performance record"""
        session = self.get_session()
        try:
            performance = session.query(TopicPerformance).filter(
                TopicPerformance.grade == grade,
                TopicPerformance.lesson == lesson,
                TopicPerformance.topic == topic
            ).first()

            if not performance:
                performance = TopicPerformance(
                    grade=grade,
                    lesson=lesson,
                    topic=topic
                )
                session.add(performance)

            for key, value in performance_data.items():
                if hasattr(performance, key):
                    setattr(performance, key, value)

            performance.last_updated = datetime.utcnow()
            session.commit()
            self.logger.info(f"Updated topic performance: {grade}/{lesson}/{topic}")
        except Exception as e:
            session.rollback()
            self.logger.error(f"Error updating topic performance: {str(e)}")
            raise
        finally:
            session.close()

    def log_retraining(self, retraining_data: dict):
        """Log a retraining session"""
        session = self.get_session()
        try:
            retraining_log = RetrainingLog(
                retraining_type=retraining_data['type'],
                triggered_by=retraining_data['triggered_by'],
                status=retraining_data['status'],
                metrics_before=retraining_data.get('metrics_before'),
                metrics_after=retraining_data.get('metrics_after'),
                notes=retraining_data.get('notes')
            )

            if 'start_time' in retraining_data:
                retraining_log.start_time = retraining_data['start_time']
            if 'end_time' in retraining_data:
                retraining_log.end_time = retraining_data['end_time']

            session.add(retraining_log)
            session.commit()
            self.logger.info(f"Logged retraining session: {retraining_data['type']}")
            return retraining_log.id
        except Exception as e:
            session.rollback()
            self.logger.error(f"Error logging retraining: {str(e)}")
            raise
        finally:
            session.close()

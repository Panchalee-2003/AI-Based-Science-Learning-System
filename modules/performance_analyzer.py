"""
Performance Analyzer Module
Analyzes student interaction data to identify weak topics, misconceptions, and performance patterns
"""

import logging
from typing import Dict, List, Tuple, Any
from collections import defaultdict, Counter
from datetime import datetime, timedelta
import json
from modules.database_manager import DatabaseManager

class PerformanceAnalyzer:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.setup_logging()

    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.FileHandler('logs/performance_analyzer.log'), logging.StreamHandler()]
        )
        self.logger = logging.getLogger(__name__)

    def analyze_student_performance(self, student_id: str, time_window_days: int = 30) -> Dict[str, Any]:
        """Analyze a student's overall performance"""
        try:
            # Get interactions within time window
            session = self.db.get_session()
            cutoff_date = datetime.utcnow() - timedelta(days=time_window_days)

            interactions = session.query(self.db.Interaction).filter(
                self.db.Interaction.student_id == self.db.get_or_create_student(student_id).id,
                self.db.Interaction.timestamp >= cutoff_date
            ).all()

            session.close()

            if not interactions:
                return {'error': 'No interactions found for student'}

            # Calculate performance metrics
            total_questions = len([i for i in interactions if i.interaction_type in ['quiz_answer', 'question']])
            correct_answers = len([i for i in interactions if i.is_correct])
            accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0

            # Topic-wise performance
            topic_performance = defaultdict(lambda: {'attempts': 0, 'correct': 0, 'time_spent': []})
            for interaction in interactions:
                if interaction.topic:
                    topic_performance[interaction.topic]['attempts'] += 1
                    if interaction.is_correct:
                        topic_performance[interaction.topic]['correct'] += 1
                    if interaction.time_spent:
                        topic_performance[interaction.topic]['time_spent'].append(interaction.time_spent)

            weak_topics = []
            for topic, data in topic_performance.items():
                accuracy_topic = (data['correct'] / data['attempts'] * 100) if data['attempts'] > 0 else 0
                avg_time = sum(data['time_spent']) / len(data['time_spent']) if data['time_spent'] else 0
                if accuracy_topic < 60:  # Threshold for weak topic
                    weak_topics.append({
                        'topic': topic,
                        'accuracy': accuracy_topic,
                        'attempts': data['attempts'],
                        'avg_time': avg_time
                    })

            # Misconceptions
            misconceptions = Counter([i.misconception_type for i in interactions if i.misconception_detected and i.misconception_type])
            common_misconceptions = [{'type': k, 'count': v} for k, v in misconceptions.most_common(5)]

            # Time spent analysis
            time_analysis = {
                'total_time': sum(i.time_spent for i in interactions if i.time_spent) or 0,
                'avg_time_per_question': sum(i.time_spent for i in interactions if i.time_spent) / len([i for i in interactions if i.time_spent]) if any(i.time_spent for i in interactions) else 0,
                'sessions_count': len(set(i.timestamp.date() for i in interactions))
            }

            return {
                'student_id': student_id,
                'time_window_days': time_window_days,
                'overall_accuracy': accuracy,
                'total_questions': total_questions,
                'weak_topics': sorted(weak_topics, key=lambda x: x['accuracy']),
                'common_misconceptions': common_misconceptions,
                'time_analysis': time_analysis,
                'recommendations': self.generate_recommendations(weak_topics, common_misconceptions)
            }

        except Exception as e:
            self.logger.error(f"Error analyzing student performance: {str(e)}")
            return {'error': str(e)}

    def analyze_topic_performance_aggregate(self, grade: str = None, lesson: str = None) -> Dict[str, Any]:
        """Analyze aggregate performance for topics across all students"""
        try:
            session = self.db.get_session()

            query = session.query(self.db.Interaction)
            if grade:
                query = query.filter(self.db.Interaction.grade == grade)
            if lesson:
                query = query.filter(self.db.Interaction.lesson == lesson)

            interactions = query.all()
            session.close()

            if not interactions:
                return {'error': 'No interactions found'}

            # Aggregate by topic
            topic_stats = defaultdict(lambda: {
                'total_attempts': 0,
                'correct_attempts': 0,
                'misconceptions': Counter(),
                'avg_time': [],
                'difficulty_distribution': Counter()
            })

            for interaction in interactions:
                if interaction.topic:
                    stats = topic_stats[interaction.topic]
                    stats['total_attempts'] += 1
                    if interaction.is_correct:
                        stats['correct_attempts'] += 1
                    if interaction.misconception_detected and interaction.misconception_type:
                        stats['misconceptions'][interaction.misconception_type] += 1
                    if interaction.time_spent:
                        stats['avg_time'].append(interaction.time_spent)
                    if interaction.difficulty_level:
                        stats['difficulty_distribution'][interaction.difficulty_level] += 1

            # Calculate metrics
            topic_analysis = {}
            for topic, stats in topic_stats.items():
                accuracy = (stats['correct_attempts'] / stats['total_attempts'] * 100) if stats['total_attempts'] > 0 else 0
                avg_time = sum(stats['avg_time']) / len(stats['avg_time']) if stats['avg_time'] else 0

                topic_analysis[topic] = {
                    'accuracy': accuracy,
                    'total_attempts': stats['total_attempts'],
                    'avg_time': avg_time,
                    'common_misconceptions': stats['misconceptions'].most_common(3),
                    'difficulty_distribution': dict(stats['difficulty_distribution']),
                    'difficulty_level': self.calculate_difficulty_level(accuracy, avg_time)
                }

            # Identify weak topics (accuracy < 50%)
            weak_topics = [topic for topic, data in topic_analysis.items() if data['accuracy'] < 50]

            return {
                'grade': grade,
                'lesson': lesson,
                'total_interactions': len(interactions),
                'unique_students': len(set(i.student_id for i in interactions)),
                'topic_analysis': topic_analysis,
                'weak_topics': weak_topics,
                'most_difficult_topics': sorted(topic_analysis.items(), key=lambda x: x[1]['accuracy'])[:5],
                'most_common_misconceptions': self.get_most_common_misconceptions(interactions)
            }

        except Exception as e:
            self.logger.error(f"Error analyzing topic performance: {str(e)}")
            return {'error': str(e)}

    def detect_misconceptions(self, interactions: List) -> List[Dict[str, Any]]:
        """Detect common misconceptions from interactions"""
        misconception_patterns = {
            'gravity_confusion': ['gravity', 'weight', 'mass'],
            'energy_conservation': ['energy', 'conservation', 'law'],
            'chemical_bonds': ['bond', 'ionic', 'covalent'],
            'photosynthesis': ['photosynthesis', 'chlorophyll', 'glucose'],
            'force_motion': ['force', 'motion', 'velocity', 'acceleration']
        }

        detected_misconceptions = []

        for interaction in interactions:
            if interaction.answer and interaction.question:
                question_lower = interaction.question.lower()
                answer_lower = interaction.answer.lower()

                for misconception, keywords in misconception_patterns.items():
                    if any(keyword in question_lower for keyword in keywords):
                        # Check for common wrong patterns
                        if self.is_common_misconception_answer(misconception, answer_lower):
                            detected_misconceptions.append({
                                'interaction_id': interaction.id,
                                'misconception_type': misconception,
                                'question': interaction.question,
                                'wrong_answer': interaction.answer,
                                'topic': interaction.topic
                            })

        return detected_misconceptions

    def is_common_misconception_answer(self, misconception_type: str, answer: str) -> bool:
        """Check if answer matches common misconception patterns"""
        misconception_indicators = {
            'gravity_confusion': ['gravity is weight', 'gravity depends on mass only'],
            'energy_conservation': ['energy disappears', 'energy is created'],
            'chemical_bonds': ['sharing electrons means losing them'],
            'photosynthesis': ['only happens at night', 'needs darkness'],
            'force_motion': ['force equals velocity', 'motion requires constant force']
        }

        indicators = misconception_indicators.get(misconception_type, [])
        return any(indicator in answer for indicator in indicators)

    def calculate_difficulty_level(self, accuracy: float, avg_time: float) -> str:
        """Calculate difficulty level based on accuracy and time"""
        if accuracy < 40 or avg_time > 300:  # Low accuracy or long time
            return 'hard'
        elif accuracy < 70 or avg_time > 180:
            return 'medium'
        else:
            return 'easy'

    def get_most_common_misconceptions(self, interactions: List) -> List[Dict[str, Any]]:
        """Get most common misconceptions across all interactions"""
        misconceptions = Counter()
        for interaction in interactions:
            if interaction.misconception_detected and interaction.misconception_type:
                misconceptions[interaction.misconception_type] += 1

        return [{'type': k, 'count': v} for k, v in misconceptions.most_common(10)]

    def generate_recommendations(self, weak_topics: List, misconceptions: List) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []

        if weak_topics:
            recommendations.append(f"Focus on weak topics: {', '.join([t['topic'] for t in weak_topics[:3]])}")

        if misconceptions:
            misconception_types = [m['type'] for m in misconceptions[:3]]
            recommendations.append(f"Address common misconceptions: {', '.join(misconception_types)}")

        if not recommendations:
            recommendations.append("Continue with current learning pace")

        return recommendations

    def update_topic_performance_table(self):
        """Update the topic_performance table with latest data"""
        try:
            # Get all grades and lessons
            session = self.db.get_session()
            grades_lessons = session.query(
                self.db.Interaction.grade,
                self.db.Interaction.lesson,
                self.db.Interaction.topic
            ).distinct().all()
            session.close()

            for grade, lesson, topic in grades_lessons:
                if grade and lesson and topic:
                    # Analyze performance for this topic
                    analysis = self.analyze_topic_performance_aggregate(grade, lesson)
                    if topic in analysis.get('topic_analysis', {}):
                        topic_data = analysis['topic_analysis'][topic]

                        performance_data = {
                            'total_attempts': topic_data['total_attempts'],
                            'correct_attempts': topic_data['correct_attempts'],
                            'average_time': topic_data['avg_time'],
                            'common_misconceptions': json.dumps(topic_data['common_misconceptions']),
                            'difficulty_level': topic_data['difficulty_level']
                        }

                        self.db.update_topic_performance(grade, lesson, topic, performance_data)

            self.logger.info("Updated topic performance table")

        except Exception as e:
            self.logger.error(f"Error updating topic performance table: {str(e)}")

    def get_performance_insights(self, grade: str = None) -> Dict[str, Any]:
        """Get comprehensive performance insights"""
        try:
            topic_analysis = self.analyze_topic_performance_aggregate(grade)

            # Get quiz performance
            session = self.db.get_session()
            quiz_sessions = session.query(self.db.QuizSession).all()
            session.close()

            quiz_performance = defaultdict(list)
            for quiz in quiz_sessions:
                quiz_performance[quiz.grade].append({
                    'score': quiz.score_percentage,
                    'time_taken': quiz.time_taken,
                    'difficulty_adapted': quiz.difficulty_adapted
                })

            insights = {
                'topic_analysis': topic_analysis,
                'quiz_performance': dict(quiz_performance),
                'recommendations': self.generate_system_recommendations(topic_analysis)
            }

            return insights

        except Exception as e:
            self.logger.error(f"Error getting performance insights: {str(e)}")
            return {'error': str(e)}

    def generate_system_recommendations(self, topic_analysis: Dict) -> List[str]:
        """Generate system-level recommendations"""
        recommendations = []

        weak_topics = topic_analysis.get('weak_topics', [])
        if weak_topics:
            recommendations.append(f"Develop additional resources for weak topics: {', '.join(weak_topics[:3])}")

        misconceptions = topic_analysis.get('most_common_misconceptions', [])
        if misconceptions:
            misconception_types = [m['type'] for m in misconceptions[:3]]
            recommendations.append(f"Create targeted remediation for misconceptions: {', '.join(misconception_types)}")

        if not recommendations:
            recommendations.append("System performance is good, continue monitoring")

        return recommendations

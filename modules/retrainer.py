"""
Retrainer Module
Handles periodic retraining of the AI model using collected interaction data
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json
import os
from modules.database_manager import DatabaseManager
from modules.performance_analyzer import PerformanceAnalyzer

class Retrainer:
    def __init__(self, db_manager: DatabaseManager, performance_analyzer: PerformanceAnalyzer):
        self.db = db_manager
        self.performance_analyzer = performance_analyzer
        self.model_path = "models/"
        self.setup_logging()
        os.makedirs(self.model_path, exist_ok=True)

    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.FileHandler('logs/retrainer.log'), logging.StreamHandler()]
        )
        self.logger = logging.getLogger(__name__)

    def check_retraining_needed(self, min_interactions: int = 1000, days_since_last: int = 30) -> Dict[str, Any]:
        """Check if retraining is needed based on data availability and time"""
        try:
            session = self.db.get_session()

            # Check recent interactions
            cutoff_date = datetime.utcnow() - timedelta(days=days_since_last)
            recent_interactions = session.query(self.db.Interaction).filter(
                self.db.Interaction.timestamp >= cutoff_date
            ).count()

            # Check last retraining
            last_retraining = session.query(self.db.RetrainingLog).filter(
                self.db.RetrainingLog.status == 'completed'
            ).order_by(self.db.RetrainingLog.end_time.desc()).first()

            session.close()

            days_since_last_retraining = (datetime.utcnow() - (last_retraining.end_time if last_retraining else datetime.min)).days

            needs_retraining = (
                recent_interactions >= min_interactions or
                days_since_last_retraining >= days_since_last
            )

            return {
                'needs_retraining': needs_retraining,
                'recent_interactions': recent_interactions,
                'days_since_last_retraining': days_since_last_retraining,
                'min_interactions_threshold': min_interactions,
                'days_threshold': days_since_last
            }

        except Exception as e:
            self.logger.error(f"Error checking retraining need: {str(e)}")
            return {'error': str(e)}

    def collect_training_data(self, days_back: int = 90) -> Dict[str, Any]:
        """Collect and prepare training data from interactions"""
        try:
            session = self.db.get_session()
            cutoff_date = datetime.utcnow() - timedelta(days=days_back)

            # Get interactions
            interactions = session.query(self.db.Interaction).filter(
                self.db.Interaction.timestamp >= cutoff_date
            ).all()

            # Get quiz sessions
            quiz_sessions = session.query(self.db.QuizSession).filter(
                self.db.QuizSession.completed_at >= cutoff_date
            ).all()

            session.close()

            # Prepare training data
            training_questions = []
            training_quiz_data = []

            for interaction in interactions:
                if interaction.interaction_type in ['question', 'quiz_answer']:
                    training_questions.append({
                        'question': interaction.question,
                        'answer': interaction.answer,
                        'is_correct': interaction.is_correct,
                        'grade': interaction.grade,
                        'lesson': interaction.lesson,
                        'topic': interaction.topic,
                        'difficulty_level': interaction.difficulty_level,
                        'misconception_type': interaction.misconception_type,
                        'time_spent': interaction.time_spent
                    })

            for quiz_session in quiz_sessions:
                training_quiz_data.append({
                    'grade': quiz_session.grade,
                    'lesson': quiz_session.lesson,
                    'score_percentage': quiz_session.score_percentage,
                    'time_taken': quiz_session.time_taken,
                    'total_questions': quiz_session.total_questions,
                    'difficulty_adapted': quiz_session.difficulty_adapted
                })

            # Analyze weak areas for focused retraining
            weak_topics = self.performance_analyzer.analyze_topic_performance_aggregate()
            weak_topics_list = weak_topics.get('weak_topics', [])

            training_data = {
                'questions_answers': training_questions,
                'quiz_sessions': training_quiz_data,
                'weak_topics': weak_topics_list,
                'total_interactions': len(interactions),
                'total_quiz_sessions': len(quiz_sessions),
                'date_range': f"{cutoff_date.date()} to {datetime.utcnow().date()}"
            }

            return training_data

        except Exception as e:
            self.logger.error(f"Error collecting training data: {str(e)}")
            return {'error': str(e)}

    def retrain_model(self, training_data: Dict[str, Any], retraining_type: str = 'incremental') -> Dict[str, Any]:
        """Perform model retraining"""
        try:
            self.logger.info(f"Starting {retraining_type} retraining")

            # Log retraining start
            retraining_id = self.db.log_retraining({
                'type': retraining_type,
                'triggered_by': 'scheduled',
                'status': 'running',
                'metrics_before': self._get_current_metrics()
            })

            # Simulate retraining process (in real implementation, this would train ML models)
            success = self._perform_retraining_simulation(training_data)

            # Update retraining log
            end_time = datetime.utcnow()
            status = 'completed' if success else 'failed'

            self.db.log_retraining({
                'type': retraining_type,
                'triggered_by': 'scheduled',
                'status': status,
                'start_time': datetime.utcnow() - timedelta(hours=1),  # Simulate 1 hour training
                'end_time': end_time,
                'metrics_after': self._get_updated_metrics() if success else None,
                'notes': f"Retrained with {training_data.get('total_interactions', 0)} interactions"
            })

            result = {
                'success': success,
                'retraining_type': retraining_type,
                'data_processed': training_data.get('total_interactions', 0),
                'model_updated': success,
                'timestamp': end_time.isoformat()
            }

            self.logger.info(f"Retraining completed: {result}")
            return result

        except Exception as e:
            self.logger.error(f"Error during retraining: {str(e)}")
            # Log failed retraining
            self.db.log_retraining({
                'type': retraining_type,
                'triggered_by': 'scheduled',
                'status': 'failed',
                'notes': f"Error: {str(e)}"
            })
            return {'error': str(e)}

    def _perform_retraining_simulation(self, training_data: Dict[str, Any]) -> bool:
        """Simulate the retraining process"""
        try:
            # In a real implementation, this would:
            # 1. Load current model
            # 2. Prepare training data
            # 3. Fine-tune the model
            # 4. Validate performance
            # 5. Save updated model

            questions = training_data.get('questions_answers', [])
            quiz_sessions = training_data.get('quiz_sessions', [])

            if not questions and not quiz_sessions:
                self.logger.warning("No training data available")
                return False

            # Simulate processing
            self.logger.info(f"Processing {len(questions)} Q&A interactions and {len(quiz_sessions)} quiz sessions")

            # Simulate model improvement based on weak topics
            weak_topics = training_data.get('weak_topics', [])
            if weak_topics:
                self.logger.info(f"Focusing retraining on weak topics: {weak_topics}")

            # Simulate saving updated model
            model_version = f"model_v{int(datetime.utcnow().timestamp())}"
            model_info = {
                'version': model_version,
                'training_date': datetime.utcnow().isoformat(),
                'data_size': len(questions) + len(quiz_sessions),
                'weak_topics_addressed': weak_topics
            }

            with open(os.path.join(self.model_path, f"{model_version}_info.json"), 'w') as f:
                json.dump(model_info, f, indent=2)

            return True

        except Exception as e:
            self.logger.error(f"Error in retraining simulation: {str(e)}")
            return False

    def _get_current_metrics(self) -> Dict[str, Any]:
        """Get current model performance metrics"""
        # In real implementation, this would evaluate current model
        return {
            'accuracy': 0.85,
            'precision': 0.82,
            'recall': 0.78,
            'f1_score': 0.80
        }

    def _get_updated_metrics(self) -> Dict[str, Any]:
        """Get updated model performance metrics after retraining"""
        # In real implementation, this would evaluate updated model
        return {
            'accuracy': 0.87,
            'precision': 0.84,
            'recall': 0.80,
            'f1_score': 0.82
        }

    def schedule_retraining(self, schedule_config: Dict[str, Any]):
        """Schedule periodic retraining"""
        # This would integrate with a task scheduler like APScheduler
        # For now, just log the schedule
        self.logger.info(f"Retraining scheduled with config: {schedule_config}")

        schedule_info = {
            'type': 'scheduled',
            'config': schedule_config,
            'next_run': (datetime.utcnow() + timedelta(days=schedule_config.get('interval_days', 30))).isoformat()
        }

        with open(os.path.join(self.model_path, 'retraining_schedule.json'), 'w') as f:
            json.dump(schedule_info, f, indent=2)

    def get_retraining_history(self) -> List[Dict[str, Any]]:
        """Get history of retraining sessions"""
        try:
            session = self.db.get_session()
            retrainings = session.query(self.db.RetrainingLog).order_by(
                self.db.RetrainingLog.start_time.desc()
            ).limit(10).all()
            session.close()

            return [{
                'id': r.id,
                'type': r.retraining_type,
                'triggered_by': r.triggered_by,
                'start_time': r.start_time.isoformat() if r.start_time else None,
                'end_time': r.end_time.isoformat() if r.end_time else None,
                'status': r.status,
                'notes': r.notes
            } for r in retrainings]

        except Exception as e:
            self.logger.error(f"Error getting retraining history: {str(e)}")
            return []

    def rollback_model(self, target_version: str) -> bool:
        """Rollback to a previous model version"""
        try:
            # In real implementation, this would restore a previous model
            self.logger.info(f"Rolling back to model version: {target_version}")
            return True
        except Exception as e:
            self.logger.error(f"Error rolling back model: {str(e)}")
            return False

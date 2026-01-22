"""
Database Sync Manager
Handles synchronization between database and file-based student data storage
"""

import json
import os
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

class DatabaseSyncManager:
    def __init__(self, db_path: str = "database/learning_system.db"):
        self.db_path = db_path
        self.data_path = "student_data"
        self.logger = logging.getLogger(__name__)
        
    def sync_student_profiles(self) -> Dict[str, Any]:
        """Sync student profiles from database to file storage"""
        try:
            profiles_data = {}
            
            # Connect to database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get all students
            cursor.execute("""
                SELECT s.student_id, s.grade, s.created_at,
                       COUNT(i.id) as total_interactions,
                       COUNT(CASE WHEN i.is_correct = 1 THEN 1 END) as correct_answers,
                       AVG(i.time_spent) as avg_time
                FROM students s
                LEFT JOIN interactions i ON s.id = i.student_id
                GROUP BY s.student_id
            """)
            
            for row in cursor.fetchall():
                student_id, grade, created_at, total_interactions, correct_answers, avg_time = row
                
                # Calculate performance metrics
                accuracy = (correct_answers / total_interactions * 100) if total_interactions > 0 else 0
                
                profiles_data[student_id] = {
                    "student_id": student_id,
                    "grade": grade,
                    "created_at": created_at,
                    "total_interactions": total_interactions,
                    "accuracy_percentage": round(accuracy, 2),
                    "average_time_seconds": round(avg_time, 2) if avg_time else 0,
                    "last_updated": datetime.now().isoformat()
                }
            
            conn.close()
            
            # Save to file
            self._save_to_file("student_profiles/student_profiles.json", profiles_data)
            
            self.logger.info(f"Synced {len(profiles_data)} student profiles")
            return {"success": True, "count": len(profiles_data)}
            
        except Exception as e:
            self.logger.error(f"Error syncing student profiles: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def sync_quiz_performance(self) -> Dict[str, Any]:
        """Sync quiz performance data from database to file storage"""
        try:
            quiz_data = {}
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get quiz sessions with answers
            cursor.execute("""
                SELECT s.student_id, qs.quiz_id, qs.grade, qs.lesson,
                       qs.total_questions, qs.correct_answers, qs.incorrect_answers,
                       qs.score_percentage, qs.time_taken, qs.completed_at,
                       GROUP_CONCAT(qa.question) as questions,
                       GROUP_CONCAT(qa.student_answer) as student_answers,
                       GROUP_CONCAT(qa.correct_answer) as correct_answers
                FROM quiz_sessions qs
                JOIN students s ON qs.student_id = s.id
                LEFT JOIN quiz_answers qa ON qs.id = qa.quiz_session_id
                GROUP BY qs.id
            """)
            
            for row in cursor.fetchall():
                student_id, quiz_id, grade, lesson, total_questions, correct_answers, \
                incorrect_answers, score_percentage, time_taken, completed_at, \
                questions, student_answers, correct_answers_list = row
                
                quiz_data[quiz_id] = {
                    "student_id": student_id,
                    "grade": grade,
                    "lesson": lesson,
                    "total_questions": total_questions,
                    "correct_answers": correct_answers,
                    "incorrect_answers": incorrect_answers,
                    "score_percentage": score_percentage,
                    "time_taken_seconds": time_taken,
                    "completed_at": completed_at,
                    "questions_answered": len(questions.split(',')) if questions else 0
                }
            
            conn.close()
            
            # Save to file
            self._save_to_file("quiz_performance/quiz_sessions.json", quiz_data)
            
            self.logger.info(f"Synced {len(quiz_data)} quiz sessions")
            return {"success": True, "count": len(quiz_data)}
            
        except Exception as e:
            self.logger.error(f"Error syncing quiz performance: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def sync_topic_mastery(self) -> Dict[str, Any]:
        """Sync topic mastery data from database to file storage"""
        try:
            mastery_data = {}
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get topic performance
            cursor.execute("""
                SELECT grade, lesson, topic, total_attempts, correct_attempts,
                       average_time, common_misconceptions, difficulty_level, last_updated
                FROM topic_performance
            """)
            
            for row in cursor.fetchall():
                grade, lesson, topic, total_attempts, correct_attempts, \
                average_time, common_misconceptions, difficulty_level, last_updated = row
                
                mastery_key = f"{grade}_{lesson}_{topic}"
                mastery_data[mastery_key] = {
                    "grade": grade,
                    "lesson": lesson,
                    "topic": topic,
                    "total_attempts": total_attempts,
                    "correct_attempts": correct_attempts,
                    "accuracy_percentage": round((correct_attempts / total_attempts * 100), 2) if total_attempts > 0 else 0,
                    "average_time_seconds": round(average_time, 2) if average_time else 0,
                    "common_misconceptions": json.loads(common_misconceptions) if common_misconceptions else [],
                    "difficulty_level": difficulty_level,
                    "last_updated": last_updated
                }
            
            conn.close()
            
            # Save to file
            self._save_to_file("topic_mastery/topic_mastery.json", mastery_data)
            
            self.logger.info(f"Synced {len(mastery_data)} topic mastery records")
            return {"success": True, "count": len(mastery_data)}
            
        except Exception as e:
            self.logger.error(f"Error syncing topic mastery: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def sync_misconceptions(self) -> Dict[str, Any]:
        """Sync misconceptions data from database to file storage"""
        try:
            misconception_data = {}
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get misconceptions from interactions
            cursor.execute("""
                SELECT grade, lesson, topic, misconception_type, COUNT(*) as frequency
                FROM interactions
                WHERE misconception_detected = 1
                GROUP BY grade, lesson, topic, misconception_type
                ORDER BY frequency DESC
            """)
            
            for row in cursor.fetchall():
                grade, lesson, topic, misconception_type, frequency = row
                
                key = f"{grade}_{lesson}_{topic}"
                if key not in misconception_data:
                    misconception_data[key] = {
                        "grade": grade,
                        "lesson": lesson,
                        "topic": topic,
                        "misconceptions": []
                    }
                
                misconception_data[key]["misconceptions"].append({
                    "type": misconception_type,
                    "frequency": frequency,
                    "percentage": 0  # Will be calculated below
                })
            
            # Calculate percentages
            for key, data in misconception_data.items():
                total = sum(m["frequency"] for m in data["misconceptions"])
                for m in data["misconceptions"]:
                    m["percentage"] = round((m["frequency"] / total * 100), 2)
            
            conn.close()
            
            # Save to file
            self._save_to_file("misconceptions/misconceptions.json", misconception_data)
            
            self.logger.info(f"Synced {len(misconception_data)} misconception records")
            return {"success": True, "count": len(misconception_data)}
            
        except Exception as e:
            self.logger.error(f"Error syncing misconceptions: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def sync_all_data(self) -> Dict[str, Any]:
        """Sync all data from database to file storage"""
        results = {
            "student_profiles": self.sync_student_profiles(),
            "quiz_performance": self.sync_quiz_performance(),
            "topic_mastery": self.sync_topic_mastery(),
            "misconceptions": self.sync_misconceptions()
        }
        
        return {
            "success": all(r["success"] for r in results.values()),
            "results": results,
            "sync_timestamp": datetime.now().isoformat()
        }
    
    def _save_to_file(self, filename: str, data: Dict[str, Any]) -> None:
        """Save data to JSON file"""
        file_path = os.path.join(self.data_path, filename)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_from_file(self, filename: str) -> Optional[Dict[str, Any]]:
        """Load data from JSON file"""
        file_path = os.path.join(self.data_path, filename)
        
        if not os.path.exists(file_path):
            return None
            
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

if __name__ == "__main__":
    sync_manager = DatabaseSyncManager()
    result = sync_manager.sync_all_data()
    print(json.dumps(result, indent=2))
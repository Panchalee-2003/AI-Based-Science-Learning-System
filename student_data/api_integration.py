"""
API Integration Module
Provides endpoints for file-based student data access
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

class StudentDataAPI:
    def __init__(self, data_path: str = "student_data"):
        self.data_path = data_path
        self.logger = logging.getLogger(__name__)
    
    def get_student_profile(self, student_id: str) -> Optional[Dict[str, Any]]:
        """Get student profile from file storage"""
        try:
            profiles_file = os.path.join(self.data_path, "student_profiles", "student_profiles.json")
            
            if not os.path.exists(profiles_file):
                return None
            
            with open(profiles_file, 'r', encoding='utf-8') as f:
                profiles = json.load(f)
            
            return profiles.get(student_id)
        except Exception as e:
            self.logger.error(f"Error getting student profile {student_id}: {str(e)}")
            return None
    
    def get_quiz_performance(self, quiz_id: str) -> Optional[Dict[str, Any]]:
        """Get quiz performance data from file storage"""
        try:
            quiz_file = os.path.join(self.data_path, "quiz_performance", "quiz_sessions.json")
            
            if not os.path.exists(quiz_file):
                return None
            
            with open(quiz_file, 'r', encoding='utf-8') as f:
                quizzes = json.load(f)
            
            return quizzes.get(quiz_id)
        except Exception as e:
            self.logger.error(f"Error getting quiz performance {quiz_id}: {str(e)}")
            return None
    
    def get_topic_mastery(self, grade: str, lesson: str, topic: str = None) -> List[Dict[str, Any]]:
        """Get topic mastery data from file storage"""
        try:
            mastery_file = os.path.join(self.data_path, "topic_mastery", "topic_mastery.json")
            
            if not os.path.exists(mastery_file):
                return []
            
            with open(mastery_file, 'r', encoding='utf-8') as f:
                mastery_data = json.load(f)
            
            results = []
            for key, data in mastery_data.items():
                if data.get("grade") == grade and data.get("lesson") == lesson:
                    if topic is None or data.get("topic") == topic:
                        results.append(data)
            
            return results
        except Exception as e:
            self.logger.error(f"Error getting topic mastery: {str(e)}")
            return []
    
    def get_misconceptions(self, grade: str, lesson: str, topic: str = None) -> Optional[Dict[str, Any]]:
        """Get misconceptions data from file storage"""
        try:
            misconceptions_file = os.path.join(self.data_path, "misconceptions", "misconceptions.json")
            
            if not os.path.exists(misconceptions_file):
                return None
            
            with open(misconceptions_file, 'r', encoding='utf-8') as f:
                misconceptions_data = json.load(f)
            
            key = f"{grade}_{lesson}"
            return misconceptions_data.get(key)
        except Exception as e:
            self.logger.error(f"Error getting misconceptions: {str(e)}")
            return None
    
    def get_learning_paths(self, grade: str, subject_area: str = None) -> List[Dict[str, Any]]:
        """Get learning paths from file storage"""
        try:
            learning_paths_file = os.path.join(self.data_path, "learning_paths", "learning_paths.json")
            
            if not os.path.exists(learning_paths_file):
                return []
            
            with open(learning_paths_file, 'r', encoding='utf-8') as f:
                paths_data = json.load(f)
            
            results = []
            for path_id, path_data in paths_data.get("adaptive_learning_paths", {}).items():
                if path_data.get("student_profile", {}).get("grade") == grade:
                    if subject_area is None or subject_area.lower() in path_id.lower():
                        results.append({
                            "path_id": path_id,
                            **path_data
                        })
            
            return results
        except Exception as e:
            self.logger.error(f"Error getting learning paths: {str(e)}")
            return []
    
    def get_science_concepts(self, grade: str, lesson: str = None) -> Optional[Dict[str, Any]]:
        """Get science concepts data from file storage"""
        try:
            concepts_file = os.path.join(self.data_path, "science_concepts", f"{grade.lower().replace(' ', '')}_science_topics.json")
            
            if not os.path.exists(concepts_file):
                return None
            
            with open(concepts_file, 'r', encoding='utf-8') as f:
                concepts_data = json.load(f)
            
            if lesson:
                return concepts_data.get("topics", {}).get(lesson)
            
            return concepts_data
        except Exception as e:
            self.logger.error(f"Error getting science concepts: {str(e)}")
            return None
    
    def get_quiz_questions_for_generation(self, grade: str, lesson: str, count: int = 10) -> List[Dict[str, Any]]:
        """Get quiz questions patterns for generating new quizzes"""
        try:
            concepts_data = self.get_science_concepts(grade, lesson)
            
            if not concepts_data or "quiz_patterns" not in concepts_data:
                return []
            
            questions = []
            for pattern in concepts_data["quiz_patterns"].get("multiple_choice", []):
                question_data = {
                    "question_template": pattern.get("question_template"),
                    "options": pattern.get("options", []),
                    "correct_answer": pattern.get("correct_answer"),
                    "explanation": pattern.get("explanation"),
                    "lesson": lesson,
                    "grade": grade
                }
                questions.append(question_data)
            
            # Return requested count or all available
            return questions[:count] if count > 0 else questions
        except Exception as e:
            self.logger.error(f"Error getting quiz questions for generation: {str(e)}")
            return []
    
    def get_model_paper_structure(self, grade: str, lesson: str, paper_type: str = "standard") -> Optional[Dict[str, Any]]:
        """Get model paper structure for generation"""
        try:
            concepts_data = self.get_science_concepts(grade, lesson)
            
            if not concepts_data:
                return None
            
            # Create model paper structure based on concepts
            concepts = concepts_data.get("concepts", [])
            
            paper_structure = {
                "title": f"{grade} - {lesson} Model Paper",
                "grade": grade,
                "lesson": lesson,
                "paper_type": paper_type,
                "time_limit": "2 hours",
                "total_marks": 100,
                "sections": [
                    {
                        "title": "Multiple Choice Questions",
                        "type": "mcq",
                        "marks_per_question": 2,
                        "questions": []
                    },
                    {
                        "title": "Short Answer Questions", 
                        "type": "short_answer",
                        "marks_per_question": 5,
                        "questions": []
                    },
                    {
                        "title": "Essay Questions",
                        "type": "essay",
                        "marks_per_question": 10,
                        "questions": []
                    }
                ]
            }
            
            # Generate questions based on concepts
            for i, concept in enumerate(concepts[:5], 1):  # Limit to 5 concepts
                # MCQ
                paper_structure["sections"][0]["questions"].append({
                    "number": i,
                    "question": f"Define {concept.get('concept', 'the concept')}.",
                    "type": "mcq"
                })
                
                # Short answer
                paper_structure["sections"][1]["questions"].append({
                    "number": i,
                    "question": f"Explain the concept of {concept.get('concept', 'the concept')} with examples.",
                    "marks": 5,
                    "type": "short_answer"
                })
                
                # Essay (every other concept)
                if i % 2 == 0:
                    paper_structure["sections"][2]["questions"].append({
                        "number": i//2,
                        "question": f"Discuss the importance of {concept.get('concept', 'the concept')} in daily life.",
                        "marks": 10,
                        "type": "essay"
                    })
            
            return paper_structure
        except Exception as e:
            self.logger.error(f"Error getting model paper structure: {str(e)}")
            return None
    
    def get_adaptive_recommendations(self, student_id: str, grade: str) -> List[str]:
        """Get adaptive learning recommendations for a student"""
        try:
            profile = self.get_student_profile(student_id)
            
            if not profile:
                return ["Student profile not found"]
            
            recommendations = profile.get("adaptive_recommendations", [])
            
            # Add topic-specific recommendations based on weak topics
            weak_topics = profile.get("learning_profile", {}).get("weak_topics", [])
            for topic in weak_topics:
                recommendations.append(f"Focus on {topic} - practice with visual aids")
            
            return recommendations
        except Exception as e:
            self.logger.error(f"Error getting adaptive recommendations: {str(e)}")
            return ["Error generating recommendations"]

if __name__ == "__main__":
    api = StudentDataAPI()
    
    # Test the API
    print("Testing Student Data API...")
    
    # Test getting science concepts
    concepts = api.get_science_concepts("Grade 10", "1.Chemical basis of life")
    print(f"Science concepts: {concepts is not None}")
    
    # Test getting quiz questions
    questions = api.get_quiz_questions_for_generation("Grade 10", "1.Chemical basis of life", 5)
    print(f"Quiz questions found: {len(questions)}")
    
    # Test getting model paper structure
    paper = api.get_model_paper_structure("Grade 10", "1.Chemical basis of life")
    print(f"Model paper structure: {paper is not None}")
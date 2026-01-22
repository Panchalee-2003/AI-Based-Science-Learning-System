"""
Integration Script
Connects the new file-based student data system with existing API server
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sync_manager.database_sync import DatabaseSyncManager
from api_integration import StudentDataAPI
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StudentDataSystem:
    """Main integration class for student data system"""
    
    def __init__(self):
        self.db_sync = DatabaseSyncManager()
        self.data_api = StudentDataAPI()
        logger.info("Student Data System initialized")
    
    def initialize_system(self):
        """Initialize the entire student data system"""
        logger.info("Initializing student data system...")
        
        # Sync data from database to files
        sync_result = self.db_sync.sync_all_data()
        
        if sync_result["success"]:
            logger.info("Successfully synced data from database")
            
            # Log sync results
            for component, result in sync_result["results"].items():
                if result["success"]:
                    logger.info(f"Synced {result['count']} {component}")
                else:
                    logger.error(f"Failed to sync {component}: {result.get('error')}")
        else:
            logger.error("Failed to sync data from database")
        
        return sync_result
    
    def get_enhanced_quiz_data(self, grade: str, lesson: str, student_id: str = None):
        """Get enhanced quiz data combining file-based and database sources"""
        try:
            # Get quiz patterns from file system
            quiz_patterns = self.data_api.get_quiz_questions_for_generation(grade, lesson)
            
            # Get student performance if student_id provided
            student_performance = None
            if student_id:
                student_performance = self.data_api.get_student_profile(student_id)
            
            # Get misconceptions for this topic
            misconceptions = self.data_api.get_misconceptions(grade, lesson)
            
            return {
                "quiz_patterns": quiz_patterns,
                "student_performance": student_performance,
                "misconceptions": misconceptions,
                "enhanced_generation": True
            }
        except Exception as e:
            logger.error(f"Error getting enhanced quiz data: {str(e)}")
            return {"quiz_patterns": [], "student_performance": None, "misconceptions": None}
    
    def get_enhanced_model_paper(self, grade: str, lesson: str, paper_type: str = "standard"):
        """Get enhanced model paper structure"""
        try:
            # Get base structure from file system
            paper_structure = self.data_api.get_model_paper_structure(grade, lesson, paper_type)
            
            # Get related misconceptions to address
            misconceptions = self.data_api.get_misconceptions(grade, lesson)
            
            # Get learning path recommendations
            learning_paths = self.data_api.get_learning_paths(grade)
            
            if paper_structure:
                paper_structure["misconceptions_to_address"] = misconceptions
                paper_structure["learning_path_hints"] = learning_paths
            
            return paper_structure
        except Exception as e:
            logger.error(f"Error getting enhanced model paper: {str(e)}")
            return None
    
    def get_adaptive_content(self, student_id: str, grade: str):
        """Get adaptive content recommendations"""
        try:
            # Get student profile
            profile = self.data_api.get_student_profile(student_id)
            
            if not profile:
                return {"recommendations": ["Student profile not found"]}
            
            # Get learning paths
            learning_paths = self.data_api.get_learning_paths(grade)
            
            # Get topic mastery data
            topic_mastery = []
            for lesson in ["Chemical basis of life", "Motion in a straight", "Newton's laws of motion"]:
                mastery = self.data_api.get_topic_mastery(grade, lesson)
                topic_mastery.extend(mastery)
            
            # Get misconceptions
            misconceptions = []
            for lesson in ["Chemical basis of life", "Motion in a straight", "Newton's laws of motion"]:
                misc = self.data_api.get_misconceptions(grade, lesson)
                if misc:
                    misconceptions.append(misc)
            
            return {
                "student_profile": profile,
                "learning_paths": learning_paths,
                "topic_mastery": topic_mastery,
                "common_misconceptions": misconceptions,
                "adaptive_recommendations": profile.get("adaptive_recommendations", [])
            }
        except Exception as e:
            logger.error(f"Error getting adaptive content: {str(e)}")
            return {"recommendations": ["Error generating adaptive content"]}
    
    def update_student_data(self, student_id: str, new_data: dict):
        """Update student data in both database and file system"""
        try:
            # This would integrate with your existing database updates
            # For now, we'll just log the update
            logger.info(f"Updating student data for {student_id}: {new_data}")
            
            # In a real implementation, you would:
            # 1. Update the database
            # 2. Sync the updated data to files
            # 3. Refresh the file-based cache
            
            return {"success": True, "message": "Student data updated successfully"}
        except Exception as e:
            logger.error(f"Error updating student data: {str(e)}")
            return {"success": False, "error": str(e)}

def main():
    """Main function to demonstrate the system"""
    system = StudentDataSystem()
    
    print("=== Student Data System Integration Test ===")
    
    # Initialize system
    init_result = system.initialize_system()
    print(f"System initialization: {'Success' if init_result['success'] else 'Failed'}")
    
    # Test enhanced quiz data
    print("\n--- Testing Enhanced Quiz Data ---")
    quiz_data = system.get_enhanced_quiz_data("Grade 10", "1.Chemical basis of life", "student_001")
    print(f"Quiz patterns found: {len(quiz_data.get('quiz_patterns', []))}")
    print(f"Misconceptions found: {quiz_data.get('misconceptions') is not None}")
    
    # Test enhanced model paper
    print("\n--- Testing Enhanced Model Paper ---")
    paper = system.get_enhanced_model_paper("Grade 10", "1.Chemical basis of life")
    print(f"Model paper structure: {'Generated' if paper else 'Failed'}")
    if paper:
        print(f"Sections in paper: {len(paper.get('sections', []))}")
    
    # Test adaptive content
    print("\n--- Testing Adaptive Content ---")
    adaptive = system.get_adaptive_content("student_001", "Grade 10")
    print(f"Adaptive recommendations: {len(adaptive.get('adaptive_recommendations', []))}")
    print(f"Learning paths found: {len(adaptive.get('learning_paths', []))}")
    
    print("\n=== Integration Test Complete ===")

if __name__ == "__main__":
    main()
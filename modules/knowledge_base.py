"""
Knowledge Base Module for Sri Lankan Science Chatbot
Manages the structured JSON knowledge base and provides search/retrieval functionality
"""

import json
import os
import re
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import logging
from collections import defaultdict

class KnowledgeBase:
    def __init__(self, knowledge_file: str = "data_input_processed/knowledge_base.json"):
        self.knowledge_file = knowledge_file
        self.knowledge_data = {}
        self.grade_index = defaultdict(list)
        self.topic_index = defaultdict(list)
        self.keyword_index = defaultdict(list)
        self.setup_logging()
        self.load_knowledge_base()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/knowledge_base.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def load_knowledge_base(self):
        """Load knowledge base from JSON file"""
        try:
            if os.path.exists(self.knowledge_file):
                with open(self.knowledge_file, 'r', encoding='utf-8') as f:
                    self.knowledge_data = json.load(f)
                self.build_indexes()
                self.logger.info(f"Loaded knowledge base with {self.get_total_files()} files")
            else:
                self.logger.warning(f"Knowledge base file {self.knowledge_file} not found")
                self.knowledge_data = {}
        except Exception as e:
            self.logger.error(f"Error loading knowledge base: {str(e)}")
            self.knowledge_data = {}
    
    def build_indexes(self):
        """Build search indexes for faster retrieval"""
        self.grade_index.clear()
        self.topic_index.clear()
        self.keyword_index.clear()

        for grade, files in self.knowledge_data.items():
            for file_data in files:
                # Index by grade
                self.grade_index[grade].append(file_data)

                # Index by topics
                for topic in file_data.get('topics', []):
                    topic_key = f"{topic['title'].lower()}"
                    self.topic_index[topic_key].append({
                        'file_data': file_data,
                        'topic': topic,
                        'grade': grade
                    })

                # Index by keywords (optimized to limit keywords per file)
                content_to_index = [
                    file_data.get('metadata', {}).get('lesson', ''),
                    ' '.join([topic['title'] + ' ' + topic['content'][:500] for topic in file_data.get('topics', [])]),  # Limit topic content
                    ' '.join([section['content'][:500] for section in file_data.get('sections', [])])  # Limit section content
                ]

                full_text = ' '.join(content_to_index).lower()
                keywords = self.extract_keywords(full_text)[:50]  # Limit to 50 keywords per file

                for keyword in keywords:
                    self.keyword_index[keyword].append({
                        'file_data': file_data,
                        'grade': grade,
                        'relevance_score': self.calculate_relevance(keyword, full_text)
                    })
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text for indexing"""
        # Remove common stop words and extract meaningful terms
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
            'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
        }
        
        # Extract words and clean them
        words = re.findall(r'\b[a-z]{3,}\b', text.lower())
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        # Add multi-word terms (scientific concepts, etc.)
        phrases = re.findall(r'\b[a-z]+\s+[a-z]+\s+[a-z]+\b', text.lower())
        keywords.extend(phrases)
        
        return list(set(keywords))
    
    def calculate_relevance(self, keyword: str, text: str) -> float:
        """Calculate relevance score for a keyword in text"""
        keyword_count = text.count(keyword.lower())
        word_count = len(text.split())
        
        if word_count == 0:
            return 0.0
        
        # Simple TF-IDF like scoring
        tf = keyword_count / word_count
        
        # Boost score if keyword appears in title or heading
        title_boost = 2.0 if keyword in text[:200] else 1.0
        
        return tf * title_boost
    
    def get_total_files(self) -> int:
        """Get total number of files in knowledge base"""
        return sum(len(files) for files in self.knowledge_data.values())
    
    def get_grades_available(self) -> List[str]:
        """Get list of available grades"""
        return list(self.knowledge_data.keys())
    
    def get_lessons_by_grade(self, grade: str) -> List[Dict[str, Any]]:
        """Get all lessons for a specific grade"""
        return self.grade_index.get(grade, [])

    def search_by_keyword(self, keyword: str, grade: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Search content by keyword"""
        keyword = keyword.lower()
        results: List[Dict[str, Any]] = []

        if keyword in self.keyword_index:
            for item in self.keyword_index[keyword]:
                if grade is None or item['grade'] == grade:
                    results.append(item)

        # Sort by relevance score
        results.sort(key=lambda x: x['relevance_score'], reverse=True)

        return results[:limit]

    def search_by_topic(self, topic_name: str, grade: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search content by topic name"""
        topic_name = topic_name.lower()
        results: List[Dict[str, Any]] = []

        # Direct topic match
        if topic_name in self.topic_index:
            for item in self.topic_index[topic_name]:
                if grade is None or item['grade'] == grade:
                    results.append(item)

        # Partial topic match
        for topic_key, items in self.topic_index.items():
            if topic_name in topic_key and topic_key != topic_name:
                for item in items:
                    if grade is None or item['grade'] == grade:
                        results.append(item)

        return results

    def get_practical_activities(self, grade: Optional[str] = None, topic: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get practical activities filtered by grade and/or topic"""
        activities: List[Dict[str, Any]] = []

        for grade_name, files in self.knowledge_data.items():
            if grade is None or grade_name == grade:
                for file_data in files:
                    for activity in file_data.get('practical_activities', []):
                        if topic is None or topic.lower() in file_data.get('metadata', {}).get('lesson', '').lower():
                            activities.append({
                                'activity': activity,
                                'grade': grade_name,
                                'lesson': file_data.get('metadata', {}).get('lesson', ''),
                                'file_data': file_data
                            })

        return activities

    def get_content_by_grade_and_topic(self, grade: str, topic: str) -> Optional[Dict[str, Any]]:
        """Get specific content for a grade and topic"""
        lessons = self.get_lessons_by_grade(grade)

        for file_data in lessons:
            lesson_name = file_data.get('metadata', {}).get('lesson', '').lower()
            if topic.lower() in lesson_name:
                return file_data

        # Search in topics
        for topic_item in self.search_by_topic(topic, grade):
            return topic_item['file_data']

        return None

    def find_similar_content(self, grade: str, topic: str, search_higher_grades: bool = True) -> List[Dict[str, Any]]:
        """Find similar content in current or higher grades"""
        results: List[Dict[str, Any]] = []

        # Search in current grade
        current_results = self.search_by_topic(topic, grade)
        results.extend([{
            'file_data': item['file_data'],
            'topic': item['topic'],
            'grade': item['grade'],
            'source': 'current_grade'
        } for item in current_results])

        # Search in higher grades if requested
        if search_higher_grades:
            try:
                current_grade_num = int(grade.replace('Grade ', '').replace(' ', ''))
                available_grades = self.get_grades_available()

                for available_grade in available_grades:
                    try:
                        grade_num = int(available_grade.replace('Grade ', '').replace(' ', ''))
                        if grade_num > current_grade_num:
                            higher_results = self.search_by_topic(topic, available_grade)
                            results.extend([{
                                'file_data': item['file_data'],
                                'topic': item['topic'],
                                'grade': item['grade'],
                                'source': 'higher_grade'
                            } for item in higher_results])
                    except ValueError:
                        continue
            except ValueError:
                pass

        return results

    def get_lesson_summary(self, grade: str, lesson: str) -> Optional[Dict[str, Any]]:
        """Get a summary of a specific lesson"""
        lessons = self.get_lessons_by_grade(grade)

        for file_data in lessons:
            lesson_name = file_data.get('metadata', {}).get('lesson', '').lower()
            if lesson.lower() in lesson_name:
                topics = file_data.get('topics', [])
                activities = file_data.get('practical_activities', [])

                return {
                    'metadata': file_data.get('metadata', {}),
                    'topics_summary': [{
                        'number': topic['number'],
                        'title': topic['title'],
                        'content_preview': topic['content'][:200] + '...' if len(topic['content']) > 200 else topic['content']
                    } for topic in topics],
                    'activities_count': len(activities),
                    'practical_activities': activities[:3],  # First 3 activities
                    'total_topics': len(topics)
                }

        return None

    def get_qa_content(self, grade: str, question: str) -> List[Dict[str, Any]]:
        """Get content relevant to a student's question"""
        # Extract keywords from question
        keywords = self.extract_keywords(question)

        relevant_content: List[Dict[str, Any]] = []

        # Search by each keyword
        for keyword in keywords:
            results = self.search_by_keyword(keyword, grade, limit=5)
            relevant_content.extend(results)

        # Remove duplicates and sort by relevance
        seen = set()
        unique_results: List[Dict[str, Any]] = []
        for item in relevant_content:
            file_id = item['file_data'].get('metadata', {}).get('source_file', '')
            if file_id not in seen:
                seen.add(file_id)
                unique_results.append(item)

        unique_results.sort(key=lambda x: x['relevance_score'], reverse=True)

        return unique_results[:5]  # Top 5 most relevant results
    
    def save_knowledge_base(self, output_file: str = None):
        """Save knowledge base to file"""
        if output_file is None:
            output_file = self.knowledge_file
        
        try:
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(self.knowledge_data, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Knowledge base saved to {output_file}")
        except Exception as e:
            self.logger.error(f"Error saving knowledge base: {str(e)}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about the knowledge base"""
        stats: Dict[str, Any] = {
            'total_files': self.get_total_files(),
            'total_grades': len(self.knowledge_data),
            'total_topics': 0,
            'total_activities': 0,
            'total_keywords': len(self.keyword_index),
            'grades': {}
        }

        for grade, files in self.knowledge_data.items():
            grade_stats = {
                'files': len(files),
                'topics': 0,
                'activities': 0
            }

            for file_data in files:
                grade_stats['topics'] += len(file_data.get('topics', []))
                grade_stats['activities'] += len(file_data.get('practical_activities', []))

            stats['grades'][grade] = grade_stats
            stats['total_topics'] += grade_stats['topics']
            stats['total_activities'] += grade_stats['activities']

        return stats

def main():
    """Test the knowledge base functionality"""
    kb = KnowledgeBase()
    
    print("Knowledge Base Statistics:")
    stats = kb.get_statistics()
    print(json.dumps(stats, indent=2))
    
    # Test search functionality
    print("\nTesting search for 'growth':")
    results = kb.search_by_keyword('growth', 'Grade 6')
    for result in results[:3]:
        file_data = result['file_data']
        lesson = file_data.get('metadata', {}).get('lesson', 'Unknown')
        print(f"- Found in: {lesson} (Grade {result['grade']}) - Relevance: {result['relevance_score']:.3f}")

if __name__ == "__main__":
    main()

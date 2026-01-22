"""
Content Retriever Module for Sri Lankan Science Chatbot
Provides grade-aware content retrieval and intelligent response generation
"""

import re
from typing import Dict, List, Optional, Any
import logging
from modules.knowledge_base import KnowledgeBase

class ContentRetriever:
    def __init__(self, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/content_retriever.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def extract_key_concepts(self, question: str) -> List[str]:
        """Extract key concepts from student's question"""
        # Define science-related keywords and concepts
        science_concepts: Dict[str, List[str]] = {
            'living': ['living', 'organism', 'life', 'grow', 'growth', 'reproduce', 'breathe'],
            'plants': ['plant', 'photosynthesis', 'leaf', 'root', 'stem', 'flower', 'seed'],
            'animals': ['animal', 'mammal', 'bird', 'fish', 'reptile', 'insect'],
            'matter': ['matter', 'solid', 'liquid', 'gas', 'mass', 'volume', 'density'],
            'energy': ['energy', 'heat', 'light', 'sound', 'electricity', 'power'],
            'forces': ['force', 'push', 'pull', 'gravity', 'friction', 'pressure'],
            'environment': ['environment', 'ecosystem', 'pollution', 'conservation'],
            'chemistry': ['acid', 'base', 'salt', 'chemical', 'reaction', 'element'],
            'physics': ['physics', 'motion', 'speed', 'acceleration', 'wave', 'magnetism'],
            'biology': ['cell', 'tissue', 'organ', 'system', 'genetics', 'evolution']
        }

        question_lower = question.lower()
        found_concepts: List[str] = []

        for category, keywords in science_concepts.items():
            for keyword in keywords:
                if keyword in question_lower:
                    found_concepts.append(keyword)

        # Add extracted keywords from knowledge base
        kb_keywords = self.kb.extract_keywords(question)
        found_concepts.extend(kb_keywords)

        return list(set(found_concepts))
    
    def retrieve_content_for_grade(self, grade: str, question: str) -> Dict[str, Any]:
        """Retrieve relevant content for a specific grade"""
        concepts = self.extract_key_concepts(question)

        # Search by concepts
        relevant_content: List[Dict[str, Any]] = []
        for concept in concepts:
            results = self.kb.search_by_keyword(concept, grade, limit=3)
            relevant_content.extend(results)

        # Remove duplicates based on file name
        unique_content: List[Dict[str, Any]] = []
        seen_files: set[str] = set()

        for item in relevant_content:
            file_name: str = item['file_data'].get('metadata', {}).get('source_file', '')
            if file_name not in seen_files:
                seen_files.add(file_name)
                unique_content.append(item)

        # Fallback: If no content found via keywords, try direct file lookup
        if not unique_content:
            unique_content = self._search_by_source_file(grade, question)

        # Sort by relevance score
        unique_content.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

        return {
            'grade': grade,
            'question': question,
            'concepts': concepts,
            'relevant_content': unique_content[:5],  # Top 5 results
            'found_in_current_grade': len(unique_content) > 0
        }
    
    def _search_by_source_file(self, grade: str, query: str) -> List[Dict[str, Any]]:
        """Search for content by matching source file name"""
        results: List[Dict[str, Any]] = []
        query_lower = query.lower()
        
        # Get all lessons for the grade
        lessons = self.kb.get_lessons_by_grade(grade)
        
        for file_data in lessons:
            source_file = file_data.get('metadata', {}).get('source_file', '').lower()
            lesson_name = file_data.get('metadata', {}).get('lesson', '').lower()
            
            # Check if query matches source file or lesson name
            if (query_lower in source_file or 
                source_file in query_lower or 
                query_lower in lesson_name or 
                lesson_name in query_lower):
                results.append({
                    'file_data': file_data,
                    'grade': grade,
                    'relevance_score': 1.0  # High relevance for direct match
                })
        
        return results
    
    def check_out_of_syllabus(self, grade: str, question: str) -> Dict[str, Any]:
        """Check if content is out of current grade syllabus and find in higher grades"""
        concepts = self.extract_key_concepts(question)
        current_grade_content = self.retrieve_content_for_grade(grade, question)
        
        if current_grade_content['found_in_current_grade']:
            return {
                'is_out_of_syllabus': False,
                'current_grade_content': current_grade_content,
                'higher_grade_content': []
            }
        
        # Search in higher grades
        higher_grade_content: List[Dict[str, Any]] = []
        current_grade_num = self._extract_grade_number(grade)

        if current_grade_num:
            available_grades = sorted(self.kb.get_grades_available(),
                                   key=lambda x: self._extract_grade_number(x) or 0)

            for higher_grade in available_grades:
                higher_grade_num = self._extract_grade_number(higher_grade)
                if higher_grade_num and higher_grade_num > current_grade_num:
                    higher_results = self.retrieve_content_for_grade(higher_grade, question)
                    if higher_results['found_in_current_grade']:
                        higher_grade_content.append({
                            'grade': higher_grade,
                            'content': higher_results
                        })
        
        return {
            'is_out_of_syllabus': len(current_grade_content['relevant_content']) == 0,
            'current_grade_content': current_grade_content,
            'higher_grade_content': higher_grade_content[:3]  # Top 3 higher grades
        }
    
    def _extract_grade_number(self, grade_str: str) -> Optional[int]:
        """Extract numeric grade from grade string"""
        match = re.search(r'\d+', grade_str)
        return int(match.group()) if match else None
    
    def generate_explanation(self, content_data: Dict[str, Any], simple: bool = True) -> str:
        """Generate simple explanation from content"""
        if not content_data.get('relevant_content'):
            return "I couldn't find relevant information in the textbook for your question."
        
        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        
        # Try to find the most relevant topic
        topics = file_data.get('topics', [])
        best_topic = None
        
        if topics:
            concepts = content_data.get('concepts', [])
            for topic in topics:
                topic_text = (topic.get('title', '') + ' ' + topic.get('content', '')).lower()
                if any(concept.lower() in topic_text for concept in concepts):
                    best_topic = topic
                    break
            
            if not best_topic:
                best_topic = topics[0]  # Use first topic as fallback
        
        if best_topic:
            explanation = self._simplify_text(best_topic['content'], simple)
            return f"Based on your Grade {content_data['grade']} textbook:\n\n{explanation}"
        
        # Fallback to lesson content
        lesson_name = file_data.get('metadata', {}).get('lesson', '')
        if lesson_name:
            return f"I found information about '{lesson_name}' in your Grade {content_data['grade']} textbook, but I need more specific content to explain your question clearly. Could you ask about a specific aspect of this topic?"
        
        return "I found some related information, but it's not specific enough to answer your question clearly."
    
    def _simplify_text(self, text: str, simple: bool = True) -> str:
        """Simplify textbook content for student understanding"""
        if not simple:
            return text
        
        # Basic text simplification
        text = re.sub(r'\d+\.\d+\s*', '', text)  # Remove topic numbers
        text = re.sub(r'Fig\.\s*\d+[\.\d]*\s*[^:]*:', '', text)  # Remove figure references
        text = re.sub(r'\n\s*\n', '\n\n', text)  # Remove excessive newlines
        text = text.strip()
        
        # Split into sentences and simplify
        sentences = re.split(r'[.!?]+', text)
        simplified_sentences: List[str] = []

        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 10:  # Keep meaningful sentences
                simplified_sentences.append(sentence)

        return '. '.join(simplified_sentences[:3]) + '.'  # Return first 3 simplified sentences
    
    def suggest_practical_activity(self, grade: str, topic: str) -> Dict[str, Any]:
        """Suggest practical activities related to the topic"""
        activities = self.kb.get_practical_activities(grade, topic)
        
        if not activities:
            # Try broader search
            concepts = self.extract_key_concepts(topic)
            for concept in concepts:
                activities = self.kb.get_practical_activities(grade, concept)
                if activities:
                    break
        
        if activities:
            best_activity = activities[0]
            activity_data = best_activity['activity']
            
            return {
                'found': True,
                'title': activity_data.get('title', 'Practical Activity'),
                'type': activity_data.get('type', 'home_activity'),
                'content': activity_data.get('content', ''),
                'materials': activity_data.get('materials', ''),
                'lesson': best_activity['lesson'],
                'grade': best_activity['grade']
            }
        
        return {
            'found': False,
            'message': f"No specific practical activities found for this topic in Grade {grade}."
        }
    
    def generate_interactive_question(self, content_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate an interactive question based on the content"""
        if not content_data.get('relevant_content'):
            return {
                'question': None,
                'message': "No content available to generate a question."
            }
        
        best_content = content_data['relevant_content'][0]
        file_data = best_content['file_data']
        
        # Look for exercise questions in the content
        sections = file_data.get('sections', [])
        for section in sections:
            if section.get('type') == 'exercise':
                return {
                    'question': section.get('content', '')[:200] + '...',
                    'type': 'textbook_question',
                    'source': 'textbook_exercise'
                }
        
        # Generate a simple question based on topics
        topics = file_data.get('topics', [])
        if topics:
            topic = topics[0]
            topic_title = topic.get('title', '')
            
            # Create a simple question
            if 'characteristics' in topic_title.lower():
                return {
                    'question': f"Can you name two main characteristics of {topic_title.replace('Characteristics of', '').strip()}?",
                    'type': 'conceptual',
                    'source': 'generated'
                }
            elif 'process' in topic_title.lower() or 'how' in topic_title.lower():
                return {
                    'question': f"Can you explain the process of {topic_title} in your own words?",
                    'type': 'explanation',
                    'source': 'generated'
                }
            else:
                return {
                    'question': f"What have you learned about {topic_title}?",
                    'type': 'recall',
                    'source': 'generated'
                }
        
        return {
            'question': "Can you summarize what you learned from this topic?",
            'type': 'general',
            'source': 'fallback'
        }
    
    def evaluate_student_answer(self, question: str, student_answer: str, expected_content: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate student's answer and provide feedback"""
        if not expected_content.get('relevant_content'):
            return {
                'evaluation': 'no_content',
                'feedback': "I don't have enough information to evaluate your answer.",
                'score': 0
            }
        
        # Extract key concepts from expected content
        best_content = expected_content['relevant_content'][0]
        file_data = best_content['file_data']
        
        # Get relevant keywords from the content
        content_text = ''
        for topic in file_data.get('topics', []):
            content_text += ' ' + topic.get('content', '')
        
        expected_keywords = self.kb.extract_keywords(content_text)
        student_keywords = self.kb.extract_keywords(student_answer)
        
        # Calculate overlap
        matching_keywords = set(expected_keywords) & set(student_keywords)
        relevance_score = len(matching_keywords) / max(len(expected_keywords), 1)
        
        # Generate feedback
        if relevance_score >= 0.6:
            evaluation = 'excellent'
            feedback = "Excellent answer! You've understood the key concepts well."
        elif relevance_score >= 0.4:
            evaluation = 'good'
            feedback = "Good answer! You've covered most of the important points."
        elif relevance_score >= 0.2:
            evaluation = 'partial'
            feedback = "You're on the right track, but you could add more details about the key concepts."
        else:
            evaluation = 'needs_improvement'
            feedback = "Your answer needs more detail. Try to include the main concepts we discussed."
        
        # Suggest improvements
        missing_keywords = set(expected_keywords) - set(student_keywords)
        if missing_keywords and relevance_score < 0.6:
            suggestions = list(missing_keywords)[:3]
            feedback += f" Consider mentioning: {', '.join(suggestions)}."
        
        return {
            'evaluation': evaluation,
            'feedback': feedback,
            'score': int(relevance_score * 100),
            'matching_keywords': list(matching_keywords),
            'missing_keywords': list(missing_keywords)
        }

def main():
    """Test the content retriever functionality"""
    kb = KnowledgeBase()
    cr = ContentRetriever(kb)
    
    # Test content retrieval
    grade = "Grade 6"
    question = "What are the characteristics of living organisms?"
    
    print(f"Testing question: {question}")
    print(f"Grade: {grade}")
    
    content = cr.retrieve_content_for_grade(grade, question)
    explanation = cr.generate_explanation(content)
    
    print(f"\nExplanation:\n{explanation}")
    
    # Test practical activity suggestion
    activity = cr.suggest_practical_activity(grade, "living organisms")
    print(f"\nPractical Activity:\n{activity}")
    
    # Test interactive question
    interactive_q = cr.generate_interactive_question(content)
    print(f"\nInteractive Question:\n{interactive_q}")

if __name__ == "__main__":
    main()

"""
Text Processor Module for Sri Lankan Science Chatbot
Handles extraction and preprocessing of text files into structured JSON format
"""

import os
import re
import json
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import logging

class TextProcessor:
    def __init__(self, input_dir: str = "data_input_processed", output_dir: str = "data_input_processed"):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/text_processor.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def extract_grade_from_path(self, file_path: str) -> str:
        """Extract grade number from file path"""
        match = re.search(r'Grade (\d+)', file_path)
        return match.group(1) if match else "unknown"
    
    def extract_lesson_info(self, content: str) -> Dict[str, str]:
        """Extract lesson information from content"""
        lesson_info: Dict[str, str] = {}

        # Extract grade
        grade_match = re.search(r'Grade:\s*(\d+)', content)
        if grade_match:
            lesson_info['grade'] = grade_match.group(1)

        # Extract subject
        subject_match = re.search(r'Subject:\s*(.+)', content)
        if subject_match:
            lesson_info['subject'] = subject_match.group(1).strip()

        # Extract lesson title
        lesson_match = re.search(r'Lesson:\s*(.+)', content)
        if lesson_match:
            lesson_info['lesson'] = lesson_match.group(1).strip()

        return lesson_info
    
    def extract_sections(self, content: str) -> List[Dict[str, Any]]:
        """Extract different sections from the content"""
        sections: List[Dict[str, Any]] = []

        # Define section patterns
        section_patterns = [
            (r'(?:Activity|Let\'s do the following activity)[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.)', 'activity'),
            (r'(?i)experiment[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.)', 'experiment'),
            (r'Assignment[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.)', 'assignment'),
            (r'Summary[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.)', 'summary'),
            (r'Exercise[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.)', 'exercise'),
        ]

        # Extract sections using patterns
        for pattern, section_type in section_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                section_content = match.group().strip()
                if len(section_content) > 20:  # Filter out very short matches
                    sections.append({
                        'type': section_type,
                        'content': section_content,
                        'is_practical': section_type in ['activity', 'experiment', 'assignment']
                    })

        return sections
    
    def extract_topics(self, content: str) -> List[Dict[str, str]]:
        """Extract main topics and subtopics from content"""
        topics: List[Dict[str, str]] = []

        # Find numbered topics (like "1.1 Characteristics of Organisms")
        topic_pattern = r'(\d+\.\d+)\s+([A-Z][^.]*?)(?=\n|\Z)'
        topic_matches = re.finditer(topic_pattern, content)

        for match in topic_matches:
            topic_number = match.group(1)
            topic_title = match.group(2).strip()

            # Find content for this topic until next topic or major section
            start_pos = match.end()
            next_topic_match = re.search(topic_pattern, content[start_pos:])
            if next_topic_match:
                end_pos = start_pos + next_topic_match.start()
            else:
                end_pos = len(content)

            topic_content = content[start_pos:end_pos].strip()

            topics.append({
                'number': topic_number,
                'title': topic_title,
                'content': topic_content
            })

        # If no numbered topics found, try to extract major sections
        if not topics:
            major_sections = re.split(r'\n[A-Z][A-Z\s]{5,}\n', content)
            for i, section in enumerate(major_sections):
                if len(section.strip()) > 50:
                    topics.append({
                        'number': f"{i+1}.0",
                        'title': f"Section {i+1}",
                        'content': section.strip()
                    })

        return topics
    
    def extract_practical_activities(self, content: str) -> List[Dict[str, str]]:
        """Extract practical and home activities"""
        activities: List[Dict[str, str]] = []

        # Activity patterns - expanded to catch more variations
        activity_patterns = [
            r'Activity\s+\d+[\.\d]*[:\s]*([^\n]*?)[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Let\'s do the following activity[\s\S]*?You will need[:\s]*([^\n]*?)[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Assignment\s+\d+[\.\d]*[:\s]*([^\n]*?)[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Let us do the following activity[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Let us carry out the following activity[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Activity\s+\d+[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Activity[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Experiment\s+\d+[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Experiment[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Practical\s+Activity[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
            r'Home\s+Activity[\s\S]*?(?=\n\n|\n[A-Z]|\d+\.|\Z)',
        ]

        for pattern in activity_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                activity_title = match.group(1).strip() if match.groups() else "Activity"
                activity_content = match.group().strip()

                # Extract materials if present
                materials_match = re.search(r'(?:You will need|Materials needed)[:\s]*([^\n]*?)[\s\S]*?(?:Method|Procedure)[:\s]*', activity_content, re.IGNORECASE)
                materials = materials_match.group(1).strip() if materials_match else ""

                # Determine activity type
                activity_type = 'practical'
                if 'experiment' in activity_content.lower():
                    activity_type = 'experiment'
                elif 'home activity' in activity_content.lower():
                    activity_type = 'home_activity'
                elif 'assignment' in activity_content.lower():
                    activity_type = 'assignment'

                # Only add if content is substantial (more than 50 characters)
                if len(activity_content) > 50:
                    activities.append({
                        'type': activity_type,
                        'title': activity_title if activity_title else "Activity",
                        'content': activity_content,
                        'materials': materials
                    })

        return activities
    
    def extract_images_references(self, content: str) -> List[str]:
        """Extract image references from content"""
        image_patterns = [
            r'Fig\.\s*\d+[\.\d]*\s*([^:]*)',
            r'Figure\s*\d+[\.\d]*\s*([^:]*)',
            r'\[Image:\s*([^\]]*)\]'
        ]
        
        images = []
        for pattern in image_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            images.extend([match.strip() for match in matches if match.strip()])
        
        return list(set(images))  # Remove duplicates
    
    def process_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Process a single text file and return structured data"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()

            # Extract basic information
            lesson_info = self.extract_lesson_info(content)
            grade = lesson_info.get('grade', self.extract_grade_from_path(file_path))

            # Extract different components
            topics = self.extract_topics(content)
            sections = self.extract_sections(content)
            activities = self.extract_practical_activities(content)
            images = self.extract_images_references(content)

            # Create structured data
            structured_data: Dict[str, Any] = {
                'metadata': {
                    'grade': grade,
                    'subject': lesson_info.get('subject', 'Science'),
                    'lesson': lesson_info.get('lesson', os.path.basename(file_path).replace('.txt', '')),
                    'source_file': os.path.basename(file_path),
                    'processed_date': datetime.now().isoformat(),
                    'file_path': file_path
                },
                'topics': topics,
                'sections': sections,
                'practical_activities': activities,
                'images': images,
                'full_content': content,
                'word_count': len(content.split()),
                'character_count': len(content)
            }

            self.logger.info(f"Processed: {file_path} - Grade {grade}, {len(topics)} topics, {len(activities)} activities")
            return structured_data

        except Exception as e:
            self.logger.error(f"Error processing file {file_path}: {str(e)}")
            return None

    def process_file_from_content(self, content: str, filename: str) -> Optional[Dict[str, Any]]:
        """Process content directly and return structured data"""
        try:
            # Extract basic information
            lesson_info = self.extract_lesson_info(content)
            grade = lesson_info.get('grade', 'unknown')

            # Extract different components
            topics = self.extract_topics(content)
            sections = self.extract_sections(content)
            activities = self.extract_practical_activities(content)
            images = self.extract_images_references(content)

            # Create structured data
            structured_data: Dict[str, Any] = {
                'metadata': {
                    'grade': grade,
                    'subject': lesson_info.get('subject', 'Science'),
                    'lesson': lesson_info.get('lesson', filename.replace('.txt', '')),
                    'source_file': filename,
                    'processed_date': datetime.now().isoformat(),
                    'file_path': f"uploaded/{filename}"
                },
                'topics': topics,
                'sections': sections,
                'practical_activities': activities,
                'images': images,
                'full_content': content,
                'word_count': len(content.split()),
                'character_count': len(content)
            }

            self.logger.info(f"Processed content from: {filename} - Grade {grade}, {len(topics)} topics, {len(activities)} activities")
            return structured_data

        except Exception as e:
            self.logger.error(f"Error processing content from {filename}: {str(e)}")
            return None

    def process_all_files(self) -> Dict[str, List[Dict[str, Any]]]:
        """Process all text files in the input directory"""
        all_data: Dict[str, List[Dict[str, Any]]] = {}

        if not os.path.exists(self.input_dir):
            self.logger.error(f"Input directory {self.input_dir} does not exist")
            return all_data

        # Walk through all grade folders
        for grade_folder in os.listdir(self.input_dir):
            grade_path = os.path.join(self.input_dir, grade_folder)

            if os.path.isdir(grade_path):
                grade_data: List[Dict[str, Any]] = []

                for file_name in os.listdir(grade_path):
                    if file_name.endswith('.txt'):
                        file_path = os.path.join(grade_path, file_name)
                        processed_data = self.process_file(file_path)

                        if processed_data:
                            grade_data.append(processed_data)

                if grade_data:
                    all_data[grade_folder] = grade_data
                    self.logger.info(f"Processed {len(grade_data)} files from {grade_folder}")

        return all_data
    
    def save_to_json(self, data: Dict, output_file: str = None) -> str:
        """Save processed data to JSON file"""
        if output_file is None:
            output_file = os.path.join(self.output_dir, 'knowledge_base.json')
        
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Saved knowledge base to {output_file}")
        return output_file
    
    def generate_summary_report(self, data: Dict) -> str:
        """Generate a summary report of processed data"""
        report = []
        report.append("Science Knowledge Base Processing Report")
        report.append("=" * 50)
        report.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        total_files = 0
        total_topics = 0
        total_activities = 0
        
        for grade, files in data.items():
            report.append(f"Grade {grade}: {len(files)} files")
            
            for file_data in files:
                total_files += 1
                total_topics += len(file_data['topics'])
                total_activities += len(file_data['practical_activities'])
                
                lesson = file_data['metadata']['lesson']
                topics_count = len(file_data['topics'])
                activities_count = len(file_data['practical_activities'])
                
                report.append(f"  - {lesson}: {topics_count} topics, {activities_count} activities")
        
        report.append("")
        report.append(f"Total: {total_files} files, {total_topics} topics, {total_activities} activities")
        
        report_text = "\n".join(report)
        
        # Save report
        report_file = os.path.join(self.output_dir, 'processing_report.txt')
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        self.logger.info(f"Saved processing report to {report_file}")
        return report_text

def main():
    """Main function to run the text processor"""
    processor = TextProcessor()
    
    print("Starting text processing...")
    data = processor.process_all_files()
    
    if data:
        # Save to JSON
        json_file = processor.save_to_json(data)
        
        # Generate report
        report = processor.generate_summary_report(data)
        
        print(f"\nProcessing complete!")
        print(f"Knowledge base saved to: {json_file}")
        print(f"Processing report generated")
        print(f"\n{report}")
    else:
        print("No data processed. Please check the input directory.")

if __name__ == "__main__":
    main()

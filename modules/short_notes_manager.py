#!/usr/bin/env python3
"""
Short Notes Manager
Handles loading, processing, and serving system-generated short notes
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ShortNotesManager:
    """Manages system short notes for the learning system"""
    
    def __init__(self, base_path: str = "data_input_processed"):
        self.base_path = Path(base_path)
        self.short_notes_cache = {}
        self.grade_lessons_cache = {}
        self.search_index = {}
        
    def load_all_short_notes(self) -> Dict:
        """Load all short notes and create searchable index"""
        logger.info("Loading all short notes...")
        
        all_notes = {}
        search_index = {}
        
        for grade_num in range(6, 12):
            grade = f"Grade {grade_num}"
            grade_path = self.base_path / grade / "short notes"
            
            if not grade_path.exists():
                continue
                
            grade_notes = {}
            grade_lessons = []
            
            # Get all short notes files
            note_files = list(grade_path.glob("*.txt"))
            
            for note_file in note_files:
                try:
                    # Extract lesson info from filename
                    lesson_name = note_file.stem.replace(" - Short Notes", "")
                    
                    # Read file content
                    with open(note_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Parse short note content
                    note_data = self._parse_short_note_content(content, lesson_name)
                    
                    grade_notes[lesson_name] = note_data
                    grade_lessons.append(lesson_name)
                    
                    # Add to search index
                    self._add_to_search_index(search_index, note_data, grade, lesson_name)
                    
                except Exception as e:
                    logger.error(f"Error loading {note_file}: {e}")
                    continue
            
            all_notes[grade] = grade_notes
            self.grade_lessons_cache[grade] = sorted(grade_lessons)
        
        self.short_notes_cache = all_notes
        self.search_index = search_index
        
        logger.info(f"Loaded {len(all_notes)} grades with short notes")
        return all_notes
    
    def _parse_short_note_content(self, content: str, lesson_name: str) -> Dict:
        """Parse short note content and extract structured data"""
        lines = content.split('\n')
        
        note_data = {
            'title': lesson_name,
            'grade': '',
            'content': content,
            'sections': {},
            'key_concepts': [],
            'definitions': [],
            'facts': [],
            'revision_points': []
        }
        
        current_section = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Extract grade from header
            if line.startswith('# ') and 'Grade' in line:
                grade_match = re.search(r'Grade (\d+)', line)
                if grade_match:
                    note_data['grade'] = f"Grade {grade_match.group(1)}"
            
            # Identify sections
            if line.startswith('### '):
                current_section = line.replace('### ', '').strip()
                note_data['sections'][current_section] = []
            elif line.startswith('#### '):
                current_section = line.replace('#### ', '').strip()
                note_data['sections'][current_section] = []
            
            # Extract bullet points and key information
            if line.startswith('- ') or line.startswith('•'):
                content_text = line[2:].strip()
                
                # Categorize content
                if current_section and 'definition' in current_section.lower():
                    note_data['definitions'].append(content_text)
                elif current_section and ('concept' in current_section.lower() or 'overview' in current_section.lower()):
                    note_data['key_concepts'].append(content_text)
                elif current_section and 'fact' in current_section.lower():
                    note_data['facts'].append(content_text)
                elif current_section and 'revision' in current_section.lower():
                    note_data['revision_points'].append(content_text)
            
            # Add content to current section
            if current_section and line:
                note_data['sections'][current_section].append(line)
        
        return note_data
    
    def _add_to_search_index(self, index: Dict, note_data: Dict, grade: str, lesson: str):
        """Add note data to search index"""
        # Index title
        index[note_data['title'].lower()] = {
            'grade': grade,
            'lesson': lesson,
            'type': 'title'
        }
        
        # Index key concepts
        for concept in note_data['key_concepts']:
            words = concept.lower().split()
            for word in words:
                if len(word) > 3:  # Only index meaningful words
                    if word not in index:
                        index[word] = []
                    index[word].append({
                        'grade': grade,
                        'lesson': lesson,
                        'type': 'concept'
                    })
        
        # Index definitions
        for definition in note_data['definitions']:
            words = definition.lower().split()
            for word in words:
                if len(word) > 3:
                    if word not in index:
                        index[word] = []
                    index[word].append({
                        'grade': grade,
                        'lesson': lesson,
                        'type': 'definition'
                    })
    
    def get_short_notes_by_grade(self, grade: str) -> Dict:
        """Get all short notes for a specific grade"""
        if not self.short_notes_cache:
            self.load_all_short_notes()
        
        return self.short_notes_cache.get(grade, {})
    
    def get_short_note_by_grade_lesson(self, grade: str, lesson: str) -> Optional[Dict]:
        """Get a specific short note by grade and lesson"""
        if not self.short_notes_cache:
            self.load_all_short_notes()
        
        grade_notes = self.short_notes_cache.get(grade, {})
        return grade_notes.get(lesson)
    
    def get_lessons_by_grade(self, grade: str) -> List[str]:
        """Get list of lessons for a specific grade"""
        if not self.short_notes_cache:
            self.load_all_short_notes()
        
        return self.grade_lessons_cache.get(grade, [])
    
    def search_short_notes(self, query: str, limit: int = 10) -> List[Dict]:
        """Search short notes by query"""
        if not self.short_notes_cache:
            self.load_all_short_notes()
        
        query = query.lower().strip()
        results = []
        
        # Split query into individual words
        query_words = query.split()
        
        for word in query_words:
            if word in self.search_index:
                for match in self.search_index[word]:
                    result = {
                        'grade': match['grade'],
                        'lesson': match['lesson'],
                        'type': match['type'],
                        'relevance': 1
                    }
                    
                    # Check if already in results
                    existing = next((r for r in results if r['grade'] == result['grade'] and r['lesson'] == result['lesson']), None)
                    if existing:
                        existing['relevance'] += 1
                    else:
                        results.append(result)
        
        # Sort by relevance and return top results
        results.sort(key=lambda x: x['relevance'], reverse=True)
        return results[:limit]
    
    def get_all_grades(self) -> List[str]:
        """Get list of all available grades"""
        if not self.short_notes_cache:
            self.load_all_short_notes()
        
        return list(self.short_notes_cache.keys())
    
    def get_statistics(self) -> Dict:
        """Get statistics about loaded short notes"""
        if not self.short_notes_cache:
            self.load_all_short_notes()
        
        total_notes = sum(len(grade_notes) for grade_notes in self.short_notes_cache.values())
        
        stats = {
            'total_notes': total_notes,
            'grades_count': len(self.short_notes_cache),
            'grades': {}
        }
        
        for grade, notes in self.short_notes_cache.items():
            stats['grades'][grade] = {
                'notes_count': len(notes),
                'lessons': list(notes.keys())
            }
        
        return stats
    
    def export_to_json(self, output_path: str = "database/short_notes.json"):
        """Export all short notes to JSON format"""
        if not self.short_notes_cache:
            self.load_all_short_notes()
        
        export_data = {
            'metadata': {
                'export_date': '2025-12-27',
                'total_notes': sum(len(grade_notes) for grade_notes in self.short_notes_cache.values()),
                'grades': list(self.short_notes_cache.keys())
            },
            'short_notes': self.short_notes_cache,
            'search_index': self.search_index
        }
        
        output_file = Path(output_path)
        output_file.parent.mkdir(exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported short notes to {output_path}")
        return output_path

# Global instance
short_notes_manager = ShortNotesManager()

# Utility functions
def get_short_notes_manager():
    """Get the global short notes manager instance"""
    return short_notes_manager

def load_short_notes():
    """Load all short notes (convenience function)"""
    return short_notes_manager.load_all_short_notes()

if __name__ == "__main__":
    # Test the short notes manager
    manager = ShortNotesManager()
    notes = manager.load_all_short_notes()
    
    print("Short Notes Manager Test:")
    print(f"Loaded {len(notes)} grades")
    
    for grade, grade_notes in notes.items():
        print(f"{grade}: {len(grade_notes)} notes")
        for lesson in list(grade_notes.keys())[:3]:  # Show first 3 lessons
            print(f"  - {lesson}")
    
    # Test search
    results = manager.search_short_notes("photosynthesis")
    print(f"\nSearch results for 'photosynthesis': {len(results)} found")
    
    # Export to JSON
    manager.export_to_json()
    print("Exported to JSON")

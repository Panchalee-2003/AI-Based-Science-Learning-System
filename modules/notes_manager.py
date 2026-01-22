"""
Notes Manager Module for Sri Lankan Science Chatbot
Manages student notes for lessons and topics
"""

import json
import os
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

class NotesManager:
    def __init__(self, notes_file: str = 'database/notes.json'):
        self.notes_file = notes_file
        self.setup_logging()
        self._ensure_notes_file()

    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/notes_manager.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def _ensure_notes_file(self):
        """Ensure notes file exists"""
        os.makedirs(os.path.dirname(self.notes_file), exist_ok=True)
        if not os.path.exists(self.notes_file):
            with open(self.notes_file, 'w') as f:
                json.dump({'notes': []}, f, indent=2)

    def _load_notes(self) -> Dict[str, Any]:
        """Load notes from file"""
        try:
            with open(self.notes_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.logger.warning(f"Notes file corrupted or missing, creating new one")
            return {'notes': []}

    def _save_notes(self, data: Dict[str, Any]):
        """Save notes to file"""
        with open(self.notes_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def create_note(self, grade: str, lesson: str, topic: str, content: str, student_id: Optional[str] = None) -> Dict[str, Any]:
        """Create a new note"""
        data = self._load_notes()

        note = {
            'id': f"note_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(data['notes'])}",
            'grade': grade,
            'lesson': lesson,
            'topic': topic,
            'content': content,
            'student_id': student_id or 'anonymous',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'tags': []
        }

        data['notes'].append(note)
        self._save_notes(data)

        self.logger.info(f"Created note for {grade} - {lesson}: {topic}")
        return {
            'success': True,
            'note': note,
            'message': 'Note created successfully'
        }

    def get_notes_by_lesson(self, grade: str, lesson: str, student_id: Optional[str] = None) -> Dict[str, Any]:
        """Get all notes for a specific lesson"""
        data = self._load_notes()
        notes = []

        for note in data['notes']:
            if note['grade'] == grade and note['lesson'] == lesson:
                if student_id is None or note['student_id'] == student_id:
                    notes.append(note)

        # Sort by creation date (newest first)
        notes.sort(key=lambda x: x['created_at'], reverse=True)

        return {
            'success': True,
            'notes': notes,
            'count': len(notes),
            'grade': grade,
            'lesson': lesson
        }

    def get_notes_by_topic(self, grade: str, topic: str, student_id: Optional[str] = None) -> Dict[str, Any]:
        """Get all notes for a specific topic"""
        data = self._load_notes()
        notes = []

        for note in data['notes']:
            if note['grade'] == grade and topic.lower() in note['topic'].lower():
                if student_id is None or note['student_id'] == student_id:
                    notes.append(note)

        # Sort by creation date (newest first)
        notes.sort(key=lambda x: x['created_at'], reverse=True)

        return {
            'success': True,
            'notes': notes,
            'count': len(notes),
            'grade': grade,
            'topic': topic
        }

    def get_all_notes(self, grade: Optional[str] = None, student_id: Optional[str] = None) -> Dict[str, Any]:
        """Get all notes, optionally filtered by grade"""
        data = self._load_notes()
        notes = data['notes']

        if grade:
            notes = [n for n in notes if n['grade'] == grade]

        if student_id:
            notes = [n for n in notes if n['student_id'] == student_id]

        # Sort by creation date (newest first)
        notes.sort(key=lambda x: x['created_at'], reverse=True)

        # Group by lesson for better organization
        notes_by_lesson = {}
        for note in notes:
            lesson_key = f"{note['grade']} - {note['lesson']}"
            if lesson_key not in notes_by_lesson:
                notes_by_lesson[lesson_key] = []
            notes_by_lesson[lesson_key].append(note)

        return {
            'success': True,
            'notes': notes,
            'notes_by_lesson': notes_by_lesson,
            'count': len(notes),
            'grade': grade
        }

    def update_note(self, note_id: str, content: str, student_id: Optional[str] = None) -> Dict[str, Any]:
        """Update an existing note"""
        data = self._load_notes()

        for i, note in enumerate(data['notes']):
            if note['id'] == note_id:
                # Check if user has permission to edit
                if student_id and note['student_id'] != student_id:
                    return {
                        'success': False,
                        'error': 'Permission denied: You can only edit your own notes'
                    }

                note['content'] = content
                note['updated_at'] = datetime.now().isoformat()
                self._save_notes(data)

                self.logger.info(f"Updated note {note_id}")
                return {
                    'success': True,
                    'note': note,
                    'message': 'Note updated successfully'
                }

        return {
            'success': False,
            'error': 'Note not found'
        }

    def delete_note(self, note_id: str, student_id: Optional[str] = None) -> Dict[str, Any]:
        """Delete a note"""
        data = self._load_notes()

        for i, note in enumerate(data['notes']):
            if note['id'] == note_id:
                # Check if user has permission to delete
                if student_id and note['student_id'] != student_id:
                    return {
                        'success': False,
                        'error': 'Permission denied: You can only delete your own notes'
                    }

                deleted_note = data['notes'].pop(i)
                self._save_notes(data)

                self.logger.info(f"Deleted note {note_id}")
                return {
                    'success': True,
                    'note': deleted_note,
                    'message': 'Note deleted successfully'
                }

        return {
            'success': False,
            'error': 'Note not found'
        }

    def add_tag_to_note(self, note_id: str, tag: str, student_id: Optional[str] = None) -> Dict[str, Any]:
        """Add a tag to a note"""
        data = self._load_notes()

        for note in data['notes']:
            if note['id'] == note_id:
                if student_id and note['student_id'] != student_id:
                    return {
                        'success': False,
                        'error': 'Permission denied'
                    }

                if tag not in note['tags']:
                    note['tags'].append(tag)
                    note['updated_at'] = datetime.now().isoformat()
                    self._save_notes(data)

                return {
                    'success': True,
                    'note': note,
                    'message': 'Tag added successfully'
                }

        return {
            'success': False,
            'error': 'Note not found'
        }

    def remove_tag_from_note(self, note_id: str, tag: str, student_id: Optional[str] = None) -> Dict[str, Any]:
        """Remove a tag from a note"""
        data = self._load_notes()

        for note in data['notes']:
            if note['id'] == note_id:
                if student_id and note['student_id'] != student_id:
                    return {
                        'success': False,
                        'error': 'Permission denied'
                    }

                if tag in note['tags']:
                    note['tags'].remove(tag)
                    note['updated_at'] = datetime.now().isoformat()
                    self._save_notes(data)

                return {
                    'success': True,
                    'note': note,
                    'message': 'Tag removed successfully'
                }

        return {
            'success': False,
            'error': 'Note not found'
        }

    def get_note_statistics(self) -> Dict[str, Any]:
        """Get statistics about notes"""
        data = self._load_notes()
        notes = data['notes']

        stats = {
            'total_notes': len(notes),
            'notes_by_grade': {},
            'notes_by_lesson': {},
            'recent_notes': len([n for n in notes if (datetime.now() - datetime.fromisoformat(n['created_at'])).days <= 7])
        }

        for note in notes:
            grade = note['grade']
            lesson = note['lesson']

            if grade not in stats['notes_by_grade']:
                stats['notes_by_grade'][grade] = 0
            stats['notes_by_grade'][grade] += 1

            lesson_key = f"{grade} - {lesson}"
            if lesson_key not in stats['notes_by_lesson']:
                stats['notes_by_lesson'][lesson_key] = 0
            stats['notes_by_lesson'][lesson_key] += 1

        return {
            'success': True,
            'statistics': stats
        }

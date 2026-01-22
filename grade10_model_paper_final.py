#!/usr/bin/env python3
"""
Grade 10 Model Paper Generator for Sri Lankan Science
Creates comprehensive model papers with 5 sections:
- Section A: 5 MCQs with 4 options each
- Section B: 5 Short Answer Questions (2-3 sentences each)
- Section C: 5 Long Answer/Essay Questions (detailed)
- Section D: 5 Problem Solving/Case Studies
- Section E: 5 Practical/Applied Questions

All with complete answers based on Grade 10 lesson content
"""

import re
import random
from typing import Dict, List, Any, Optional
from pathlib import Path

class Grade10ModelPaperGenerator:
    def __init__(self):
        self.base_path = Path("data_input_processed/Grade 10")
        self.lessons_path = self.base_path / "lessons"
        self.model_papers_path = self.base_path / "model papers"
        
        # Ensure directories exist
        self.model_papers_path.mkdir(parents=True, exist_ok=True)
        
        # Grade 10 lessons list - numbered format
        self.grade10_lessons = [
            "1.Chemical basis of life",
            "2.Motion in a straight",
            "3.Structure of matter",
            "4.Newton's laws of motion",
            "5.Friction",
            "6.Structure and functions of the plant and animal cell",
            "7.Quantification of elements and compounds",
            "8.Characteristics of living organisms",
            "9.Resultant force",
            "10.Chemical bonds",
            "11.Turning effect of a force",
            "12.Equilibrium of forces",
            "13.Biophere",
            "14.Continuity of life",
            "15.Hydrostatic pressure and its applications",
            "16.Changes in matter",
            "17.Rate of Reactions",
            "18.Work energy and power",
            "19.Current electricity",
            "20.Inheritance"
        ]
        
        # Subject classification for better question generation
        self.subject_classification = {
            "chemical": ["1.Chemical basis of life", "3.Structure of matter", "7.Quantification of elements and compounds", 
                        "10.Chemical bonds", "16.Changes in matter", "17.Rate of Reactions"],
            "physics": ["2.Motion in a straight", "4.Newton's laws of motion", "5.Friction", "9.Resultant force", 
                       "11.Turning effect of a force", "12.Equilibrium of forces", "15.Hydrostatic pressure and its applications",
                       "18.Work energy and power", "19.Current electricity"],
            "biology": ["6.Structure and functions of the plant and animal cell", "8.Characteristics of living organisms",
                       "13.Biophere", "14.Continuity of life", "20.Inheritance"]
        }
        
        print(f"Grade 10 Model Paper Generator initialized")
        print(f"Found {len(self.grade10_lessons)} lessons to process")

    def read_lesson_content(self, lesson_name: str) -> Optional[str]:
        """Read lesson content from file"""
        try:
            lesson_file = self.lessons_path / f"{lesson_name}.txt"
            
            if not lesson_file.exists():
                print(f"Warning: Could not find lesson file for {lesson_name}")
                return None
            
            with open(lesson_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            print(f"Successfully loaded content for {lesson_name}")
            return content
            
        except Exception as e:
            print(f"Error reading lesson {lesson_name}: {e}")
            return None

    def extract_key_concepts(self, content: str) -> List[str]:
        """Extract key concepts from lesson content for Grade 10"""
        concepts = []
        
        # Remove header information
        content = re.sub(r'Grade:.*?\n', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Subject:.*?\n', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Lesson:.*?\n', '', content, flags=re.IGNORECASE)
        
        # Extract important terms and definitions
        definition_patterns = [
            r'\b([A-Z][a-zA-Z\s]+)\s+(?:is|are|refers to|means|defined as|consists of|includes|contains)\s+([^.]+)',
            r'\b([A-Z][a-zA-Z\s]+)\s+(?:process|method|system|type|category|group|class|law|principle|function|mechanism)',
        ]
        
        for pattern in definition_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple) and len(match) == 2:
                    concept = match[0].strip()
                    definition = match[1].strip()
                    if concept and 3 < len(concept) < 50:
                        concepts.append(f"{concept}: {definition[:100]}...")
        
        return concepts[:15]  # Return top 15 concepts

    def determine_subject(self, lesson_name: str) -> str:
        """Determine the subject category for better question generation"""
        for subject, lessons in self.subject_classification.items():
            if lesson_name in lessons:
                return subject
        return "general"

    def generate_mcq_questions(self, content: str, lesson_name: str, subject: str) -> List[Dict[str, Any]]:
        """Generate 5 MCQ questions"""
        mcqs = []
        
        concepts = self.extract_key_concepts(content)
        
        # Subject-specific MCQ patterns
        if subject == "chemical":
            questions = [
                "What is the main chemical concept discussed in this lesson?",
                "Which statement correctly describes the chemical principles covered?",
                "What is the primary characteristic of the chemical processes explained?",
                "Which compound or element is the focus of this lesson?",
                "What property or characteristic is emphasized in this chemistry topic?"
            ]
        elif subject == "physics":
            questions = [
                "What is the main physical principle discussed in this lesson?",
                "Which statement correctly explains the physics concepts covered?",
                "What is the primary characteristic of the physical phenomena described?",
                "Which physical law or principle is the focus of this lesson?",
                "What relationship or calculation is emphasized in this physics topic?"
            ]
        elif subject == "biology":
            questions = [
                "What is the main biological concept discussed in this lesson?",
                "Which statement correctly describes the biological principles covered?",
                "What is the primary characteristic of the biological processes explained?",
                "Which organism or biological system is the focus of this lesson?",
                "What function or characteristic is emphasized in this biology topic?"
            ]
        else:
            questions = [
                "What is the main concept discussed in this lesson?",
                "Which statement is correct about the topic covered?",
                "What is a key feature of the subject matter?",
                "Which description best fits the lesson content?",
                "What is the primary focus of this scientific topic?"
            ]
        
        for i in range(5):
            question_text = questions[i]
            
            # Generate answer options
            if concepts:
                # Use real concepts for options
                correct_answer = concepts[0].split(':')[0].strip() if ':' in concepts[0] else concepts[0]
                distractors = []
                
                for other_concept in concepts[1:4]:
                    if len(distractors) < 3:
                        distractor = other_concept.split(':')[0].strip() if ':' in other_concept else other_concept
                        if distractor != correct_answer and distractor not in distractors:
                            distractors.append(distractor)
                
                # Fill remaining with generic distractors
                while len(distractors) < 3:
                    generic_distractors = [
                        "This concept is not discussed in the lesson",
                        "This is not a valid scientific term for this topic",
                        "This contradicts the lesson content",
                        "This is irrelevant to the subject matter"
                    ]
                    distractor = random.choice(generic_distractors)
                    if distractor not in distractors:
                        distractors.append(distractor)
            else:
                correct_answer = "The lesson focuses on advanced scientific principles"
                distractors = [
                    "The content discusses unrelated mathematical concepts",
                    "This lesson covers historical events without scientific basis",
                    "The material is primarily about language arts",
                    "This focuses on physical education without scientific content"
                ]
            
            # Shuffle options
            options = [correct_answer] + distractors
            random.shuffle(options)
            correct_index = options.index(correct_answer)
            
            mcqs.append({
                'question': question_text,
                'options': options,
                'correct_answer': correct_index
            })
        
        return mcqs

    def generate_short_answer_questions(self, content: str, lesson_name: str, subject: str) -> List[Dict[str, Any]]:
        """Generate 5 short answer questions (2-3 sentences each)"""
        questions = []
        
        concepts = self.extract_key_concepts(content)
        
        # Subject-specific question patterns
        if subject == "chemical":
            question_patterns = [
                "Define the main chemical concept and give one example.",
                "What is the significance of chemical processes in everyday life?",
                "Explain how chemical reactions occur based on this lesson.",
                "Describe the properties of key chemical compounds discussed.",
                "How do chemical principles apply to real-world situations?"
            ]
        elif subject == "physics":
            question_patterns = [
                "Explain the main physics concept and its applications.",
                "What is the relationship between forces and motion described?",
                "Describe how physics principles apply to daily life situations.",
                "What are the key laws or principles explained in this lesson?",
                "How do physics concepts relate to energy and work?"
            ]
        elif subject == "biology":
            question_patterns = [
                "Define the main biological concept and its importance.",
                "What is the function of the biological system discussed?",
                "Explain how living organisms maintain life processes.",
                "Describe the characteristics of living things covered.",
                "How do biological principles contribute to ecosystem balance?"
            ]
        else:
            question_patterns = [
                "What is the main scientific concept explained in this lesson?",
                "Define the key principles discussed and their significance.",
                "Explain how the scientific concepts apply to real situations.",
                "Describe the important features of the topic covered.",
                "How do the concepts relate to everyday life and applications?"
            ]
        
        for i in range(5):
            question_text = question_patterns[i]
            
            # Generate answer based on content
            if concepts:
                main_concept = concepts[0] if concepts else "scientific principles"
                if ':' in main_concept:
                    definition = main_concept.split(':', 1)[1].strip()
                    answer = f"This lesson explains {main_concept.split(':')[0].strip()}. {definition} This concept is fundamental to understanding the scientific principles discussed."
                else:
                    answer = f"This lesson focuses on {main_concept}. The content provides detailed explanations of key scientific principles and their applications. Understanding these concepts is essential for Grade 10 science education."
            else:
                answer = "This lesson covers important scientific concepts and principles. The content provides comprehensive explanations of fundamental topics in science. Students will gain valuable knowledge about scientific phenomena and their applications."
            
            questions.append({
                'question': question_text,
                'answer': answer
            })
        
        return questions

    def generate_long_answer_questions(self, content: str, lesson_name: str, subject: str) -> List[Dict[str, Any]]:
        """Generate 5 long answer/essay questions (detailed)"""
        questions = []
        
        concepts = self.extract_key_concepts(content)
        
        # Subject-specific essay patterns
        if subject == "chemical":
            question_patterns = [
                "Discuss the importance of chemical processes in daily life with suitable examples.",
                "Explain the role of chemical reactions in natural phenomena and industry.",
                "Describe the significance of chemical bonding and molecular structure.",
                "Analyze the relationship between chemical properties and applications.",
                "Evaluate the applications of chemical principles in modern technology."
            ]
        elif subject == "physics":
            question_patterns = [
                "Explain the concept of motion and forces with detailed examples.",
                "Discuss how physics principles apply to real-world situations and technology.",
                "Analyze the relationship between energy, work, and power.",
                "Describe the significance of physical laws in understanding natural phenomena.",
                "Evaluate the practical applications of physics in everyday life."
            ]
        elif subject == "biology":
            question_patterns = [
                "Explain the structure and function of biological systems with examples.",
                "Discuss the role of biological processes in maintaining life.",
                "Analyze the importance of cell structure and function in organisms.",
                "Describe how biological concepts contribute to ecosystem balance.",
                "Evaluate the significance of biological principles in environmental conservation."
            ]
        else:
            question_patterns = [
                "Discuss the main scientific concepts covered in this lesson with detailed explanations.",
                "Explain the significance of scientific principles in understanding natural phenomena.",
                "Analyze the relationship between theoretical concepts and practical applications.",
                "Describe the importance of scientific inquiry and observation in learning.",
                "Evaluate how scientific knowledge contributes to solving real-world problems."
            ]
        
        for i in range(5):
            question_text = question_patterns[i]
            
            # Generate comprehensive answer
            if concepts:
                main_concept = concepts[0] if concepts else "scientific principles"
                if ':' in main_concept:
                    concept_name = main_concept.split(':')[0].strip()
                    definition = main_concept.split(':', 1)[1].strip()
                    answer = f"""The concept of {concept_name} is fundamental to understanding this scientific topic. {definition}

This concept has wide-ranging applications in both theoretical and practical contexts. In educational settings, it helps students develop critical thinking skills and understand complex scientific relationships.

The significance of {concept_name} extends beyond the classroom into real-world applications. It helps explain natural phenomena and provides a foundation for advanced scientific studies.

Students who master this concept will be better equipped to tackle more complex scientific challenges and understand the interconnected nature of scientific principles."""
                else:
                    answer = f"""This lesson presents comprehensive coverage of important scientific concepts that form the foundation of Grade 10 science education.

The content provides detailed explanations of fundamental principles and their applications. Students learn to connect theoretical knowledge with practical examples and real-world situations.

The scientific concepts discussed in this lesson are interconnected and build upon each other to create a coherent understanding of the subject matter.

These principles are not only important for academic success but also for understanding the natural world and technological applications in everyday life."""
            else:
                answer = f"""This lesson covers essential scientific concepts and principles that are crucial for Grade 10 science education.

The content provides comprehensive explanations of fundamental topics, enabling students to develop a solid foundation in scientific understanding.

The material emphasizes the practical applications of scientific principles and their relevance to real-world situations.

Students will gain valuable knowledge that will serve as a foundation for advanced scientific studies and career preparation."""
            
            questions.append({
                'question': question_text,
                'answer': answer
            })
        
        return questions

    def generate_case_study_questions(self, content: str, lesson_name: str, subject: str) -> List[Dict[str, Any]]:
        """Generate 5 problem solving/case study questions"""
        questions = []
        
        concepts = self.extract_key_concepts(content)
        
        # Subject-specific case study patterns
        if subject == "chemical":
            question_patterns = [
                "A laboratory experiment involves chemical reactions. Design a safe procedure and explain the expected chemical outcomes.",
                "A chemical process in industry needs optimization. Analyze the factors affecting reaction efficiency and propose solutions.",
                "Environmental contamination requires chemical remediation. Propose a scientific approach to address the contamination problem.",
                "A manufacturing process involves chemical transformations. Explain how chemical principles could optimize production.",
                "A chemical safety issue arises in a workplace. Develop protocols to prevent accidents and ensure safe chemical handling."
            ]
        elif subject == "physics":
            question_patterns = [
                "A vehicle collision analysis requires understanding of forces and motion. Use physics principles to analyze the crash scenario.",
                "A construction project involves load-bearing structures. Explain how physics concepts ensure structural safety and stability.",
                "A sports activity analysis requires understanding of biomechanics. Analyze the physics behind the activity and suggest improvements.",
                "A renewable energy system design needs physics principles. Explain how these principles make the technology effective.",
                "An engineering challenge involves mechanical systems. Use physics concepts to design an efficient solution."
            ]
        elif subject == "biology":
            question_patterns = [
                "A medical diagnosis requires understanding of human body systems. Apply biological knowledge to analyze the patient's condition.",
                "An agricultural problem involves crop disease management. Use biological principles to develop a sustainable solution.",
                "An ecosystem conservation project requires understanding of species relationships. Analyze the ecological interactions and propose conservation strategies.",
                "A biotechnology application involves genetic engineering. Explain how biological concepts enable the technology.",
                "An environmental pollution problem affects local wildlife. Apply biological knowledge to restore ecosystem health."
            ]
        else:
            question_patterns = [
                "A scientific investigation requires systematic observation and analysis. Design a methodology to study the phenomenon.",
                "A technological problem needs scientific understanding to solve. Apply scientific principles to develop an innovative solution.",
                "An environmental issue requires scientific analysis. Use scientific knowledge to understand the problem and propose solutions.",
                "A health-related concern needs scientific understanding. Apply biological and chemical knowledge to address the issue.",
                "A engineering challenge requires scientific principles. Use physics and mathematics to design an effective solution."
            ]
        
        for i in range(5):
            question_text = question_patterns[i]
            
            # Generate answer based on content and subject
            if subject == "chemical":
                answer = f"""This case study requires applying chemical principles and safety protocols. 

The solution involves understanding chemical reactions, properties, and processes relevant to the scenario. Key considerations include reaction conditions, safety measures, and environmental impact.

A systematic approach should include: identifying the chemical substances involved, understanding their properties and reactions, designing safe procedures, and implementing proper safety protocols.

The expected outcomes should demonstrate how chemical principles can solve practical problems while maintaining safety and environmental responsibility."""
            elif subject == "physics":
                answer = f"""This case study requires applying physics principles to analyze and solve the problem.

The solution involves understanding forces, motion, energy, and their relationships as described in the lesson. Key considerations include Newton's laws, energy conservation, and practical applications.

A systematic approach should include: identifying the physical principles involved, analyzing the forces or energy transformations, applying relevant equations or laws, and designing solutions based on physics principles.

The expected outcomes should demonstrate how physics concepts can explain natural phenomena and solve practical engineering problems."""

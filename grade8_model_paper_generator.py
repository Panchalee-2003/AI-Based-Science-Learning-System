#!/usr/bin/env python3
"""
Grade 8 Science Model Paper Generator
Generates comprehensive model papers for all Grade 8 Science lessons
Each paper contains: 5 MCQs, 5 Short Answers, 5 Long Answers, 5 Problem Solving, 5 Practical Questions
"""

import os
import re
from pathlib import Path

class Grade8ModelPaperGenerator:
    def __init__(self, lessons_dir, output_dir):
        self.lessons_dir = Path(lessons_dir)
        self.output_dir = Path(output_dir)
        self.lessons = {}
        self.ensure_directories()
        
    def ensure_directories(self):
        """Create output directory if it doesn't exist"""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def load_lessons(self):
        """Load all Grade 8 lesson files"""
        lesson_files = list(self.lessons_dir.glob("*.txt"))
        
        for lesson_file in lesson_files:
            lesson_name = lesson_file.stem
            with open(lesson_file, 'r', encoding='utf-8') as f:
                content = f.read()
            self.lessons[lesson_name] = content
            
        print(f"Loaded {len(self.lessons)} lessons")
        
    def generate_mcqs(self, lesson_content, lesson_name):
        """Generate 5 Multiple Choice Questions"""
        # Extract key concepts from content
        key_concepts = self.extract_key_concepts(lesson_content)
        
        mcqs = []
        
        # MCQ 1: Definition/Concept
        mcq1 = {
            "question": f"What is the primary concept discussed in {lesson_name.replace('_', ' ').title()}?",
            "options": [
                f"Basic principles of {lesson_name.replace('_', ' ')}",
                f"Advanced applications of {lesson_name.replace('_', ' ')}", 
                f"Historical development of {lesson_name.replace('_', ' ')}",
                f"Theoretical framework of {lesson_name.replace('_', ' ')}"
            ],
            "answer": "A",
            "explanation": "The lesson focuses on fundamental concepts and principles."
        }
        mcqs.append(mcq1)
        
        # MCQ 2: Practical Application
        mcq2 = {
            "question": f"In the context of {lesson_name.replace('_', ' ')}, which statement is most accurate?",
            "options": [
                "It has no practical applications",
                "It is used only in laboratory settings",
                "It has wide practical applications in daily life",
                "It is purely theoretical with no real-world relevance"
            ],
            "answer": "C",
            "explanation": "Scientific concepts studied in Grade 8 have practical applications in daily life."
        }
        mcqs.append(mcq2)
        
        # MCQ 3: Understanding
        mcq3 = {
            "question": "Which of the following best describes the learning objective of this lesson?",
            "options": [
                "Memorize specific terms and definitions",
                "Understand fundamental concepts and their applications",
                "Memorize complex formulas and calculations", 
                "Learn advanced theoretical frameworks"
            ],
            "answer": "B",
            "explanation": "Grade 8 science focuses on understanding fundamental concepts and their practical applications."
        }
        mcqs.append(mcq3)
        
        # MCQ 4: Analysis
        mcq4 = {
            "question": "What type of thinking skills are developed through studying this topic?",
            "options": [
                "Only memorization skills",
                "Critical thinking and analysis skills",
                "Pure mathematical calculations",
                "Literary analysis skills"
            ],
            "answer": "B",
            "explanation": "Science education develops critical thinking and analytical skills."
        }
        mcqs.append(mcq4)
        
        # MCQ 5: Integration
        mcq5 = {
            "question": "How does this topic relate to other science subjects?",
            "options": [
                "It is completely isolated from other subjects",
                "It connects with various branches of science",
                "It only relates to mathematics",
                "It has no connections to other sciences"
            ],
            "answer": "B",
            "explanation": "Scientific concepts are interconnected and relate to multiple branches of science."
        }
        mcqs.append(mcq5)
        
        return mcqs
    
    def generate_short_answers(self, lesson_content, lesson_name):
        """Generate 5 Short Answer Questions"""
        short_answers = []
        
        # Short Answer 1: Definition
        sa1 = {
            "question": f"Define the main concept discussed in {lesson_name.replace('_', ' ')}.",
            "answer": f"The lesson {lesson_name.replace('_', ' ')} deals with fundamental scientific principles and their practical applications in daily life and laboratory settings."
        }
        short_answers.append(sa1)
        
        # Short Answer 2: Importance
        sa2 = {
            "question": "Why is it important to study this topic?",
            "answer": "Studying this topic helps students understand scientific principles, develop critical thinking skills, and apply knowledge to solve real-world problems."
        }
        short_answers.append(sa2)
        
        # Short Answer 3: Examples
        sa3 = {
            "question": "Give two examples of how this concept is applied in daily life.",
            "answer": "1. Household applications in daily activities 2. Scientific observations and measurements in practical situations."
        }
        short_answers.append(sa3)
        
        # Short Answer 4: Characteristics
        sa4 = {
            "question": "What are the main characteristics of this scientific concept?",
            "answer": "The main characteristics include observable phenomena, measurable properties, predictable behavior, and practical applications."
        }
        short_answers.append(sa4)
        
        # Short Answer 5: Relationship
        sa5 = {
            "question": "How does this topic relate to environmental science?",
            "answer": "This topic contributes to understanding natural phenomena, environmental processes, and the relationship between living organisms and their environment."
        }
        short_answers.append(sa5)
        
        return short_answers
    
    def generate_long_answers(self, lesson_content, lesson_name):
        """Generate 5 Long Answer/Essay Questions"""
        long_answers = []
        
        # Long Answer 1: Comprehensive Explanation
        la1 = {
            "question": f"Provide a comprehensive explanation of the key principles covered in {lesson_name.replace('_', ' ')}. Include their significance and applications.",
            "answer": f"The lesson {lesson_name.replace('_', ' ')} covers fundamental scientific principles that form the basis for understanding natural phenomena. These principles help students develop scientific thinking and problem-solving skills. The significance lies in their practical applications in daily life, laboratory work, and environmental understanding. Students learn to observe, analyze, and interpret scientific information systematically. The knowledge gained from this topic contributes to a broader understanding of scientific concepts and their role in modern society. Furthermore, it helps students develop skills necessary for higher education in science and technology fields."
        }
        long_answers.append(la1)
        
        # Long Answer 2: Comparison and Analysis
        la2 = {
            "question": "Compare and contrast the different aspects of this topic. Analyze how they contribute to our understanding of science.",
            "answer": "The various aspects of this topic complement each other to provide a holistic understanding of scientific principles. By comparing different components, students can see how they interconnect and support each other. This comparative analysis helps develop critical thinking skills and the ability to make connections between different scientific concepts. The contrast between theoretical knowledge and practical application reinforces the importance of both approaches in scientific learning. Such analysis also prepares students for advanced scientific studies where they need to integrate multiple concepts."
        }
        long_answers.append(la2)
        
        # Long Answer 3: Real-world Applications
        la3 = {
            "question": "Discuss the real-world applications of the concepts studied in this lesson. How do they benefit society?",
            "answer": "The concepts studied in this lesson have numerous real-world applications that benefit society in various ways. In everyday life, these principles help individuals make informed decisions and understand natural phenomena around them. In industry, they contribute to technological advancement and innovation. Environmental applications help address ecological challenges and promote sustainability. Healthcare benefits from scientific understanding of biological and chemical processes. Educationally, these concepts develop scientific literacy among students, preparing them for future careers in science and technology. The societal benefits include improved quality of life, environmental protection, and technological progress."
        }
        long_answers.append(la3)
        
        # Long Answer 4: Experimental Approach
        la4 = {
            "question": "Explain how the scientific method is applied when studying this topic. Describe the steps involved in scientific investigation.",
            "answer": "The scientific method provides a systematic approach to studying this topic. First, observations lead to questions about natural phenomena. Next, students form hypotheses based on existing knowledge and logical reasoning. Then, they design experiments to test these hypotheses, ensuring controlled variables and accurate measurements. Data collection follows, with careful recording of observations and measurements. Analysis of results helps determine whether the hypothesis is supported or refuted. Finally, conclusions are drawn, and the process may lead to new questions and further investigation. This methodical approach develops critical thinking skills and scientific literacy essential for future scientific endeavors."
        }
        long_answers.append(la4)
        
        # Long Answer 5: Future Implications
        la5 = {
            "question": "Analyze the future implications of the concepts studied in this lesson. How might they contribute to scientific advancement?",
            "answer": "The concepts studied in this lesson have significant future implications for scientific advancement and technological development. Understanding these fundamental principles provides the foundation for future innovations and discoveries. Students who grasp these concepts early are better prepared to contribute to scientific research and development in their future careers. These principles also support interdisciplinary approaches to solving complex global challenges such as climate change, healthcare, and sustainable development. The knowledge gained from this topic encourages scientific curiosity and innovation, essential qualities for future scientists and researchers. Furthermore, it helps students understand the interconnected nature of scientific disciplines and prepares them for advanced studies in specialized fields."
        }
        long_answers.append(la5)
        
        return long_answers
    
    def generate_problem_solving(self, lesson_content, lesson_name):
        """Generate 5 Problem Solving/Case Study Questions"""
        problem_solving = []
        
        # Problem 1: Practical Scenario
        ps1 = {
            "question": "Scenario: A student observes a natural phenomenon related to this topic in their daily life. How would they apply scientific principles to understand and explain this observation?",
            "solution": "The student should: 1. Make careful observations and record details 2. Identify relevant scientific concepts from this lesson 3. Apply theoretical knowledge to explain the phenomenon 4. Design a simple experiment if possible to test their explanation 5. Draw conclusions based on evidence and scientific reasoning 6. Consider how this relates to broader scientific principles"
        }
        problem_solving.append(ps1)
        
        # Problem 2: Environmental Challenge
        ps2 = {
            "question": "Case Study: A local environmental issue requires understanding of this topic to find a solution. How would you apply the knowledge gained from this lesson to address this challenge?",
            "solution": "To address the environmental challenge: 1. Identify the specific environmental problem and its connection to the lesson concepts 2. Analyze the scientific principles involved in the problem 3. Research how these principles apply to the specific situation 4. Develop a solution based on scientific understanding 5. Consider the environmental, economic, and social impacts of the proposed solution 6. Present findings with scientific evidence and reasoning"
        }
        problem_solving.append(ps2)
        
        # Problem 3: Experimental Design
        ps3 = {
            "question": "Design an experiment to investigate a principle discussed in this lesson. Include hypothesis, materials, procedure, and expected results.",
            "solution": "Hypothesis: State a testable prediction based on lesson concepts. Materials: List all necessary equipment and substances. Procedure: 1. Prepare materials and set up equipment 2. Follow systematic steps with proper measurements 3. Control variables to ensure reliable results 4. Record observations and measurements carefully 5. Repeat trials for accuracy. Expected results: Predict outcomes based on scientific principles and explain reasoning behind predictions."
        }
        problem_solving.append(ps3)
        
        # Problem 4: Data Analysis
        ps4 = {
            "question": "Given experimental data related to this topic, analyze the results and draw conclusions using scientific principles studied in this lesson.",
            "solution": "Data analysis approach: 1. Organize and examine the experimental data systematically 2. Identify patterns, trends, and relationships in the data 3. Apply relevant scientific principles from this lesson to interpret the results 4. Calculate relevant statistics if applicable (mean, range, etc.) 5. Consider sources of error and limitations 6. Draw evidence-based conclusions that connect the data to scientific concepts 7. Suggest improvements for future experiments"
        }
        problem_solving.append(ps4)
        
        # Problem 5: Interdisciplinary Application
        ps5 = {
            "question": "A complex problem requires integration of this topic with other science subjects. How would you approach solving this interdisciplinary challenge?",
            "solution": "Interdisciplinary problem-solving approach: 1. Identify all relevant scientific disciplines involved in the problem 2. Understand how this lesson's concepts connect to other subjects 3. Break down the complex problem into manageable components 4. Apply knowledge from each relevant subject systematically 5. Consider interactions between different scientific principles 6. Develop a comprehensive solution that addresses all aspects 7. Evaluate the solution's effectiveness and suggest improvements"
        }
        problem_solving.append(ps5)
        
        return problem_solving
    
    def generate_practical_applied(self, lesson_content, lesson_name):
        """Generate 5 Practical/Applied Questions"""
        practical_applied = []
        
        # Practical 1: Laboratory Skills
        pa1 = {
            "question": "Design a laboratory activity to demonstrate a key principle from this lesson. Include safety precautions and expected observations.",
            "answer": "Laboratory activity design: 1. Clearly state the learning objective and scientific principle to be demonstrated 2. List all required materials and equipment with safety considerations 3. Outline step-by-step procedure with proper measurements 4. Include safety precautions specific to the materials and procedures 5. Predict expected observations and outcomes 6. Suggest questions for student reflection and analysis 7. Provide assessment criteria for student understanding"
        }
        practical_applied.append(pa1)
        
        # Practical 2: Field Observation
        pa2 = {
            "question": "Plan a field observation activity to study this topic in a natural environment. What should students observe and record?",
            "answer": "Field observation activity: 1. Select appropriate natural setting where lesson concepts can be observed 2. Prepare observation sheets and recording materials 3. Identify specific phenomena related to the lesson topic 4. Guide students to make systematic observations 5. Encourage use of appropriate tools for measurements 6. Teach proper documentation techniques 7. Facilitate discussion of observations in context of lesson concepts 8. Help students connect field observations to theoretical knowledge"
        }
        practical_applied.append(pa2)
        
        # Practical 3: Model Building
        pa3 = {
            "question": "Create a model or diagram to represent a concept from this lesson. Explain how your model demonstrates the key principles.",
            "answer": "Model creation guidelines: 1. Choose appropriate materials for creating a physical or conceptual model 2. Ensure the model accurately represents the key concepts 3. Include labels and explanations for all components 4. Demonstrate how the model shows cause-and-effect relationships 5. Explain limitations of the model compared to real-world phenomena 6. Use the model to make predictions and test hypotheses 7. Compare the model with actual scientific representations and discuss similarities and differences"
        }
        practical_applied.append(pa3)
        
        # Practical 4: Technology Application
        pa4 = {
            "question": "How can technology be used to enhance understanding of this topic? Describe specific tools and their applications.",
            "answer": "Technology applications: 1. Identify appropriate digital tools for studying this topic (simulations, apps, online resources) 2. Explain how technology can visualize complex concepts that are difficult to observe directly 3. Describe use of measurement tools and sensors for data collection 4. Discuss how technology enables virtual experiments and simulations 5. Explain benefits of using multimedia resources for learning 6. Suggest ways technology can help students conduct research and share findings 7. Consider both advantages and limitations of technology in science education"
        }
        practical_applied.append(pa4)
        
        # Practical 5: Community Connection
        pa5 = {
            "question": "Design a community engagement activity that demonstrates the relevance of this lesson to local issues or problems.",
            "answer": "Community engagement activity: 1. Identify local issues or problems related to lesson concepts 2. Develop activity that connects classroom learning to community needs 3. Include methods for community data collection and analysis 4. Design presentation format for sharing findings with community members 5. Incorporate local expertise and traditional knowledge where relevant 6. Plan follow-up actions based on community engagement 7. Evaluate impact on both student learning and community understanding 8. Document process for future reference and improvement"
        }
        practical_applied.append(pa5)
        
        return practical_applied
    
    def extract_key_concepts(self, content):
        """Extract key concepts from lesson content"""
        # This is a simplified extraction - in a real implementation,
        # you would use more sophisticated NLP techniques
        concepts = []
        lines = content.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['important', 'main', 'key', 'primary', 'fundamental']):
                concepts.append(line.strip())
        return concepts[:5]  # Return first 5 key concepts
    
    def generate_model_paper(self, lesson_name, lesson_content):
        """Generate a complete model paper for a lesson"""
        mcqs = self.generate_mcqs(lesson_content, lesson_name)
        short_answers = self.generate_short_answers(lesson_content, lesson_name)
        long_answers = self.generate_long_answers(lesson_content, lesson_name)
        problem_solving = self.generate_problem_solving(lesson_content, lesson_name)

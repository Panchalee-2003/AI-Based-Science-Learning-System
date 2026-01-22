#!/usr/bin/env python3
"""
Grade 7 Science Quiz Generator
Creates 20 quizzes from Grade 7 short notes content following Grade 6 format.
"""

import os
import random
from typing import List, Dict, Tuple

class Grade7QuizGenerator:
    def __init__(self):
        self.grade7_topics = {
            "7.1 Plant diversity": "Plant Diversity",
            "7.2 Static Electrisity": "Static Electricity", 
            "7.3 Generation of electrisity": "Generation of Electricity",
            "7.4 Functions of Water": "Functions of Water",
            "7.5 Acids and Bases": "Acids and Bases",
            "7.6 Animal Diversity": "Animal Diversity",
            "7.7 Forms and energy and uses": "Forms and Energy and Uses",
            "7.8 The nature of the earth": "The Nature of the Earth",
            "7.9 Light": "Light",
            "7.10 The correct use of the microscope": "The Correct Use of the Microscope",
            "7.11 Sound": "Sound",
            "7.12 Biological processes": "Biological Processes",
            "7.13 Atmosphere": "Atmosphere",
            "7.14 Heat and temperature": "Heat and Temperature",
            "7.15 Soil": "Soil",
            "7.16 Force and Mortion": "Force and Motion",
            "7.17 Nutrients in food": "Nutrients in Food",
            "7.18 Minerals and rocks": "Minerals and Rocks",
            "7.19 Sources of energy": "Sources of Energy"
        }
        
        self.base_path = "data_input_processed/Grade 7/short notes"
        self.output_path = "data_input_processed/Grade 7/quiz"
        
    def read_short_notes(self, topic_key: str) -> str:
        """Read short notes content for a topic."""
        filename = f"{topic_key} - Short Notes.txt"
        filepath = os.path.join(self.base_path, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            print(f"Warning: File not found: {filepath}")
            return ""
    
    def generate_plant_diversity_questions(self) -> List[Dict]:
        """Generate questions for Plant Diversity."""
        content = self.read_short_notes("7.1 Plant diversity")
        
        return [
            # Easy questions (1-5)
            {
                "question": "What is plant diversity?",
                "options": ["The number of different plant species", "The number of animals in plants", "The size of plants", "The color of plants"],
                "correct": "A",
                "explanation": "Plant diversity refers to the wide variety of different plants found in our environment."
            },
            {
                "question": "Which of these is a characteristic of flowering plants?",
                "options": ["They produce flowers", "They don't have roots", "They live in water only", "They have no stems"],
                "correct": "A",
                "explanation": "Flowering plants are defined by their ability to produce flowers for reproduction."
            },
            {
                "question": "What is the main function of roots in plants?",
                "options": ["Make food", "Absorb water and minerals", "Produce flowers", "Release oxygen"],
                "correct": "B",
                "explanation": "Roots anchor the plant and absorb water and minerals from the soil."
            },
            {
                "question": "Which root system has one large main root?",
                "options": ["Fibrous root system", "Tap root system", "Aerial root system", "Prop root system"],
                "correct": "B",
                "explanation": "Tap root system consists of a single large root with smaller lateral roots."
            },
            {
                "question": "What is the function of leaves in plants?",
                "options": ["Anchor the plant", "Make food through photosynthesis", "Transport water", "Store waste"],
                "correct": "B",
                "explanation": "Leaves contain chlorophyll and are the main site of photosynthesis in plants."
            },
            
            # Medium questions (6-13)
            {
                "question": "Which type of venation is found in monocot plants?",
                "options": ["Reticulate venation", "Parallel venation", "Both types", "No venation"],
                "correct": "B",
                "explanation": "Monocotyledonous plants have parallel venation with parallel lines."
            },
            {
                "question": "What is the difference between monocots and dicots?",
                "options": ["Number of seed leaves", "Size of leaves", "Color of flowers", "Type of soil they grow in"],
                "correct": "A",
                "explanation": "Monocots have one seed leaf, while dicots have two seed leaves."
            },
            {
                "question": "Which of these is an example of a plant with prop roots?",
                "options": ["Mango", "Banyan", "Grass", "Coconut"],
                "correct": "B",
                "explanation": "Banyan trees have prop roots that support heavy branches."
            },
            {
                "question": "What is the function of flowers in plants?",
                "options": ["Make food", "Reproduction", "Store water", "Anchor the plant"],
                "correct": "B",
                "explanation": "Flowers are reproductive structures containing male and female parts."
            },
            {
                "question": "Which root system is found in coconut trees?",
                "options": ["Tap root system", "Fibrous root system", "Prop root system", "Aerial root system"],
                "correct": "B",
                "explanation": "Coconut trees have fibrous root systems with many small roots."
            },
            {
                "question": "What is reticulate venation?",
                "options": ["Parallel lines", "Net-like pattern", "Spiral pattern", "No pattern"],
                "correct": "B",
                "explanation": "Reticulate venation shows a net-like pattern of veins in leaves."
            },
            {
                "question": "Which part of the flower contains male reproductive parts?",
                "options": ["Gynoecium", "Androecium", "Petal", "Sepal"],
                "correct": "B",
                "explanation": "Androecium contains the male reproductive parts (stamens)."
            },
            {
                "question": "What are root nodules?",
                "options": ["Storage organs", "Structures with nitrogen-fixing bacteria", "Water storage", "Flower buds"],
                "correct": "B",
                "explanation": "Root nodules in legumes contain bacteria that fix nitrogen, enriching the soil."
            },
            
            # Hard questions (14-20)
            {
                "question": "How do different root systems help prevent soil erosion?",
                "options": ["By growing very fast", "Tap roots reach deep water, fibrous roots hold topsoil", "By producing flowers", "By changing soil color"],
                "correct": "B",
                "explanation": "Different root systems work together - tap roots reach deep water sources while fibrous roots hold topsoil in place."
            },
            {
                "question": "Which adaptation helps orchids survive in their environment?",
                "options": ["Deep tap roots", "Aerial roots for water absorption", "Large leaves", "Thick stems"],
                "correct": "B",
                "explanation": "Orchids have aerial roots that absorb water from the air, helping them survive in their natural habitat."
            },
            {
                "question": "How does plant diversity contribute to ecosystem stability?",
                "options": ["By having more flowers", "Different plants provide various ecological functions and food sources", "By growing in groups", "By changing seasons"],
                "correct": "B",
                "explanation": "Plant diversity ensures ecosystem stability by providing various ecological functions, food sources, and environmental services."
            },
            {
                "question": "What is the significance of seed dispersal methods?",
                "options": ["To make seeds heavier", "To spread plants to new areas and reduce competition", "To change seed color", "To make seeds taste better"],
                "correct": "B",
                "explanation": "Seed dispersal helps plants spread to new areas, reducing competition with parent plants and colonizing new environments."
            },
            {
                "question": "How do different leaf structures help plants capture sunlight efficiently?",
                "options": ["By being all the same size", "Various shapes and arrangements optimize light capture in different environments", "By being very thin", "By being very thick"],
                "correct": "B",
                "explanation": "Different leaf structures and arrangements allow plants to optimize sunlight capture in various environmental conditions."
            },
            {
                "question": "Why is understanding plant diversity important for medicine?",
                "options": ["To make plants grow faster", "Different plants contain various compounds useful for medicine", "To change plant colors", "To make plants smell better"],
                "correct": "B",
                "explanation": "Plant diversity provides a wide range of chemical compounds that can be used for medicinal purposes."
            },
            {
                "question": "How does vegetative reproduction benefit plant survival?",
                "options": ["It makes plants larger", "It allows rapid reproduction without seeds", "It changes flower colors", "It increases leaf size"],
                "correct": "B",
                "explanation": "Vegetative reproduction allows plants to reproduce rapidly without relying on seeds, ensuring survival even when flowering is limited."
            }
        ]
    
    def generate_static_electricity_questions(self) -> List[Dict]:
        """Generate questions for Static Electricity."""
        return [
            # Easy questions (1-5)
            {
                "question": "What is static electricity?",
                "options": ["Electricity that moves", "Buildup of electric charges on surfaces", "Electricity from batteries", "Electricity in wires"],
                "correct": "B",
                "explanation": "Static electricity is the buildup of electric charges on the surface of objects due to friction."
            },
            {
                "question": "What type of charge is created when an object loses electrons?",
                "options": ["Negative charge", "Positive charge", "Neutral charge", "No charge"],
                "correct": "B",
                "explanation": "When objects lose electrons, they become positively charged."
            },
            {
                "question": "What happens when two positive charges are brought together?",
                "options": ["They attract each other", "They repel each other", "Nothing happens", "They neutralize"],
                "correct": "B",
                "explanation": "Like charges repel each other - positive repels positive, negative repels negative."
            },
            {
                "question": "Which material can be used to create static electricity by rubbing?",
                "options": ["Glass and silk", "Water and oil", "Metal and plastic", "Wood and paper"],
                "correct": "A",
                "explanation": "Rubbing glass with silk transfers electrons, creating static electricity."
            },
            {
                "question": "What causes lightning?",
                "options": ["Wind rubbing", "Water droplets colliding and creating charge separation", "Sun heating clouds", "Earthquake movements"],
                "correct": "B",
                "explanation": "Lightning occurs when water droplets collide in clouds, creating massive static charge separation."
            },
            
            # Medium questions (6-13)
            {
                "question": "How does a gold leaf electroscope work?",
                "options": ["It produces electricity", "It detects the presence of static charges", "It stores electricity", "It measures temperature"],
                "correct": "B",
                "explanation": "A gold leaf electroscope is used to detect the presence of static electric charges."
            },
            {
                "question": "What is the difference between DC and AC current?",
                "options": ["DC flows in one direction, AC changes direction constantly", "DC is stronger than AC", "AC is safer than DC", "DC is faster than AC"],
                "correct": "A",
                "explanation": "Direct Current (DC) flows in one direction, while Alternating Current (AC) changes direction constantly."
            },
            {
                "question": "Which charging method involves bringing a charged object near an uncharged one?",
                "options": ["Friction", "Contact", "Induction", "Conduction"],
                "correct": "C",
                "explanation": "Induction occurs when a charged object is brought near an uncharged object, causing charge separation."
            },
            {
                "question": "What is the photoelectric effect?",
                "options": ["Light creating electricity", "Sound creating electricity", "Heat creating electricity", "Movement creating electricity"],
                "correct": "A",
                "explanation": "The photoelectric effect is when light energy is converted to electrical energy."
            },
            {
                "question": "Why do clothes sometimes stick together in a dryer?",
                "options": ["Because they get wet", "Due to static electricity buildup from friction", "Because of heat", "Because of cold"],
                "correct": "B",
                "explanation": "Clothes stick together due to static electricity buildup from friction during tumbling in the dryer."
            },
            {
                "question": "What is a capacitor?",
                "options": ["A device that stores static electric charges", "A type of battery", "A light bulb", "A motor"],
                "correct": "A",
                "explanation": "A capacitor is a device that stores static electric charges for later use."
            },
            {
                "question": "How do photocopiers use static electricity?",
                "options": ["To heat the paper", "To attract toner particles to the paper", "To clean the glass", "To make copies faster"],
                "correct": "B",
                "explanation": "Photocopiers use static electricity to attract toner particles to specific areas on the paper."
            },
            {
                "question": "What happens during neutralization of charged objects?",
                "options": ["They explode", "Charged objects exchange charges and become neutral", "They get hotter", "They change color"],
                "correct": "B",
                "explanation": "Neutralization occurs when charged objects exchange charges and return to a neutral state."
            },
            
            # Hard questions (14-20)
            {
                "question": "How does static electricity help maintain Earth's electrical balance?",
                "options": ["By creating wind", "Through natural phenomena like lightning that discharge built-up charges", "By making rain", "By creating tides"],
                "correct": "B",
                "explanation": "Lightning and other natural electrical phenomena help discharge built-up static charges, maintaining Earth's electrical balance."
            },
            {
                "question": "Why might someone get a small electric shock when touching metal after walking on carpet?",
                "options": ["The carpet is wet", "Static charges build up from friction and discharge through the metal", "The metal is hot", "The carpet is electric"],
                "correct": "B",
                "explanation": "Walking on carpet builds up static charges through friction, which discharge through the metal when touched."
            },
            {
                "question": "How do air purifiers use static electricity?",
                "options": ["To make air cooler", "To remove dust particles from air using charged plates", "To add fragrance", "To increase air pressure"],
                "correct": "B",
                "explanation": "Air purifiers use static charges to attract and remove dust particles from the air."
            },
            {
                "question": "What safety precautions should be taken when handling strong static electricity?",
                "options": ["No precautions needed", "Use proper insulation and avoid flammable materials", "Work in water", "Work alone"],
                "correct": "B",
                "explanation": "Strong static electricity requires proper insulation and avoidance of flammable materials to prevent accidents."
            },
            {
                "question": "How does the triboelectric series help predict static electricity generation?",
                "options": ["It shows which materials gain or lose electrons when rubbed", "It measures temperature", "It calculates energy", "It determines color"],
                "correct": "A",
                "explanation": "The triboelectric series shows the tendency of materials to gain or lose electrons when rubbed together."
            },
            {
                "question": "Why is understanding static electricity crucial for modern electronics?",
                "options": ["To make devices faster", "Electrostatic discharge can damage sensitive electronic components", "To save battery power", "To increase memory"],
                "correct": "B",
                "explanation": "Understanding static electricity is crucial because electrostatic discharge can permanently damage sensitive electronic components."
            },
            {
                "question": "How do different charging methods (friction, contact, induction) affect the distribution of charges?",
                "options": ["They all create the same charge distribution", "Friction transfers electrons, contact shares charges, induction redistributes existing charges", "They only work on metals", "They always create sparks"],
                "correct": "B",
                "explanation": "Different charging methods work differently: friction transfers electrons, contact shares charges, and induction redistributes existing charges without direct transfer."
            }
        ]
    
    def generate_acids_bases_questions(self) -> List[Dict]:
        """Generate questions for Acids and Bases."""
        return [
            # Easy questions (1-5)
            {
                "question": "What is the characteristic taste of acids?",
                "options": ["Bitter", "Sweet", "Sour", "Salty"],
                "correct": "C",
                "explanation": "Acids have a sour taste, like lemon and vinegar."
            },
            {
                "question": "What color does blue litmus paper turn in acids?",
                "options": ["Blue", "Red", "Green", "Yellow"],
                "correct": "B",
                "explanation": "Blue litmus paper turns red when exposed to acids."
            },
            {
                "question": "What is the pH range for acids?",
                "options": ["1-6",

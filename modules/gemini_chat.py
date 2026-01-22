"""
Gemini Chat Module for Sri Lankan Science Chatbot
Uses Gemini API to understand questions and format answers from system data only
"""

import os
import re
import logging
from typing import Dict, List, Optional, Any
from functools import lru_cache
import time

# Gemini API import
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

class GeminiChat:
    def __init__(self, knowledge_base, api_key: str = None):
        """Initialize Gemini Chat with knowledge base and API key"""
        self.kb = knowledge_base
        self.api_key = api_key or os.environ.get('GEMINI_API_KEY', '')
        self.model = None
        self.setup_logging()
        
        if GEMINI_AVAILABLE and self.api_key:
            self._initialize_gemini()
        else:
            self.logger.warning("Gemini API not available. Using basic search mode.")
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def _initialize_gemini(self):
        """Initialize Gemini model"""
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            self.logger.info("Gemini API initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini: {str(e)}")
            self.model = None
    
    def set_api_key(self, api_key: str):
        """Set or update the API key"""
        self.api_key = api_key
        if GEMINI_AVAILABLE and api_key:
            self._initialize_gemini()
    
    def extract_keywords(self, question: str) -> List[str]:
        """Extract key concepts from user question with enhanced scientific term recognition"""
        # Minimal stop words - preserve educational question words
        stop_words = {'the', 'a', 'an', 'be', 'been', 'being', 'have', 'has', 'had',
                      'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may',
                      'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i'}

        # Comprehensive lesson-wise scientific terms for Sri Lankan science curriculum
        # Covers ALL grades (6-11) and ALL lessons with grade-appropriate terminology
        lesson_scientific_terms = {
            # ==========================================
            # GRADE 6 - Basic Science Concepts
            # ==========================================
            "6.1 Wonders of living world": {
                'living organisms', 'non-living things', 'characteristics of life',
                'growth', 'reproduction', 'movement', 'response to stimuli',
                'nutrition', 'respiration', 'excretion', 'adaptation', 'habitat',
                'ecosystem', 'food chain', 'producers', 'consumers', 'decomposers'
            },

            "6.2 Things around us": {
                'matter', 'solid', 'liquid', 'gas', 'properties of matter',
                'hardness', 'flexibility', 'transparency', 'conductivity',
                'solubility', 'density', 'materials', 'natural materials',
                'man-made materials', 'classification'
            },

            "6.3 Water as a natural resource": {
                'water cycle', 'evaporation', 'condensation', 'precipitation',
                'groundwater', 'surface water', 'water conservation',
                'water pollution', 'pure water', 'impure water', 'filtration',
                'boiling point', 'freezing point', 'density of water'
            },

            "6.4 Energy in day to day life": {
                'energy', 'kinetic energy', 'potential energy', 'forms of energy',
                'heat energy', 'light energy', 'sound energy', 'electrical energy',
                'chemical energy', 'energy conservation', 'renewable energy',
                'non-renewable energy', 'energy transformation'
            },

            "6.5 Light and vision": {
                'light', 'reflection', 'refraction', 'absorption', 'transparent',
                'translucent', 'opaque', 'plane mirror', 'concave mirror',
                'convex mirror', 'human eye', 'cornea', 'iris', 'pupil',
                'lens', 'retina', 'optic nerve', 'vision defects'
            },

            "6.6 Sound and hearing": {
                'sound', 'sound waves', 'vibration', 'frequency', 'amplitude',
                'pitch', 'loudness', 'speed of sound', 'echo', 'human ear',
                'outer ear', 'middle ear', 'inner ear', 'eardrum', 'ossicles',
                'cochlea', 'auditory nerve', 'hearing'
            },

            "6.7 Magnets": {
                'magnet', 'magnetic field', 'north pole', 'south pole',
                'magnetic materials', 'non-magnetic materials', 'attraction',
                'repulsion', 'compass', 'electromagnet', 'magnetic induction'
            },

            "6.8 Electricity for a comfortable life": {
                'electricity', 'electric current', 'circuit', 'battery', 'bulb',
                'switch', 'conductor', 'insulator', 'parallel circuit',
                'series circuit', 'short circuit', 'electric safety', 'fuse'
            },

            "6.9 Heat and its effects": {
                'heat', 'temperature', 'thermometer', 'thermal expansion',
                'conduction', 'convection', 'radiation', 'heat transfer',
                'specific heat capacity', 'change of state', 'melting', 'boiling',
                'evaporation', 'condensation', 'freezing'
            },

            "6.10 Food related interactions": {
                'nutrition', 'carbohydrates', 'proteins', 'fats', 'vitamins',
                'minerals', 'water', 'balanced diet', 'digestion', 'digestive system',
                'stomach', 'intestines', 'absorption', 'food pyramid', 'malnutrition'
            },

            "6.11 Climate changes": {
                'weather', 'climate', 'temperature', 'precipitation', 'humidity',
                'wind', 'seasons', 'global warming', 'greenhouse effect',
                'deforestation', 'pollution', 'ozone layer', 'carbon dioxide',
                'fossil fuels', 'renewable energy', 'environmental conservation'
            },

            # ==========================================
            # GRADE 7 - Intermediate Science Concepts
            # ==========================================
            "7.1 Plant diversity": {
                'plants', 'classification of plants', 'flowering plants', 'non-flowering plants',
                'monocots', 'dicots', 'roots', 'stems', 'leaves', 'flowers', 'fruits', 'seeds',
                'photosynthesis', 'transpiration', 'pollination', 'fertilization', 'germination'
            },

            "7.2 Static Electricity": {
                'electric charge', 'positive charge', 'negative charge', 'static electricity',
                'friction', 'induction', 'conductor', 'insulator', 'electroscope',
                'lightning', 'thunderstorm', 'earthing', 'electric discharge'
            },

            "7.3 Generation of electricity": {
                'electricity generation', 'hydroelectric power', 'thermal power',
                'solar power', 'wind power', 'nuclear power', 'turbine', 'generator',
                'transformer', 'power station', 'transmission', 'distribution'
            },

            "7.4 Functions of Water": {
                'water', 'properties of water', 'solvent', 'thermal capacity',
                'surface tension', 'capillary action', 'osmosis', 'diffusion',
                'water in plants', 'water in animals', 'hydration', 'dehydration'
            },

            "7.5 Acids and Bases": {
                'acids', 'bases', 'pH', 'pH scale', 'neutral', 'acidic', 'basic',
                'indicators', 'litmus paper', 'neutralization', 'salt formation',
                'strong acid', 'weak acid', 'strong base', 'weak base'
            },

            "7.6 Animal Diversity": {
                'animals', 'vertebrates', 'invertebrates', 'mammals', 'birds', 'reptiles',
                'amphibians', 'fish', 'arthropods', 'mollusks', 'adaptation', 'habitat',
                'food chain', 'predator', 'prey', 'symbiosis', 'parasitism', 'mutualism'
            },

            "7.7 Forms and energy and uses": {
                'energy forms', 'kinetic energy', 'potential energy', 'mechanical energy',
                'heat energy', 'light energy', 'sound energy', 'chemical energy',
                'electrical energy', 'nuclear energy', 'energy conversion', 'efficiency',
                'conservation of energy', 'renewable sources', 'non-renewable sources'
            },

            "7.8 The nature of the earth": {
                'earth', 'crust', 'mantle', 'core', 'lithosphere', 'hydrosphere',
                'atmosphere', 'biosphere', 'rocks', 'igneous rocks', 'sedimentary rocks',
                'metamorphic rocks', 'rock cycle', 'minerals', 'fossils', 'earthquake'
            },

            "7.9 Light": {
                'light', 'speed of light', 'reflection', 'refraction', 'dispersion',
                'spectrum', 'colors', 'lenses', 'concave lens', 'convex lens',
                'optics', 'optical instruments', 'microscope', 'telescope', 'camera'
            },

            "7.10 The correct use of the microscope": {
                'microscope', 'light microscope', 'magnification', 'resolution',
                'objective lens', 'eyepiece', 'slide preparation', 'staining',
                'wet mount', 'dry mount', 'cell observation', 'microorganisms'
            },

            "7.11 Sound": {
                'sound waves', 'compression', 'rarefaction', 'frequency', 'wavelength',
                'amplitude', 'pitch', 'loudness', 'speed of sound', 'echo', 'reverberation',
                'ultrasound', 'infrasound', 'musical instruments', 'noise pollution'
            },

            "7.12 Biological processes": {
                'respiration', 'photosynthesis', 'transpiration', 'digestion', 'absorption',
                'assimilation', 'egestion', 'reproduction', 'growth', 'metabolism',
                'enzyme', 'hormone', 'homeostasis', 'adaptation', 'evolution'
            },

            "7.13 Atmosphere": {
                'atmosphere', 'troposphere', 'stratosphere', 'mesosphere', 'thermosphere',
                'exosphere', 'air composition', 'nitrogen', 'oxygen', 'carbon dioxide',
                'ozone layer', 'greenhouse effect', 'global warming', 'air pollution',
                'acid rain', 'weather', 'climate'
            },

            "7.14 Heat and temperature": {
                'heat', 'temperature', 'thermal equilibrium', 'thermal expansion',
                'conduction', 'convection', 'radiation', 'specific heat capacity',
                'latent heat', 'heat transfer', 'newton law of cooling', 'calorimetry'
            },

            "7.15 Soil": {
                'soil', 'soil types', 'sandy soil', 'clay soil', 'loamy soil', 'humus',
                'soil erosion', 'soil conservation', 'composting', 'fertilizers',
                'soil profile', 'topsoil', 'subsoil', 'bedrock', 'soil organisms'
            },

            "7.16 Force and Motion": {
                'force', 'motion', 'newton laws', 'inertia', 'acceleration', 'velocity',
                'speed', 'distance', 'displacement', 'mass', 'weight', 'gravity',
                'friction', 'balanced forces', 'unbalanced forces', 'momentum'
            },

            "7.17 Nutrients in food": {
                'nutrients', 'carbohydrates', 'proteins', 'fats', 'vitamins', 'minerals',
                'fiber', 'water', 'calories', 'balanced diet', 'malnutrition', 'deficiency',
                'food pyramid', 'food groups', 'digestion', 'nutrient absorption'
            },

            "7.18 Minerals and rocks": {
                'minerals', 'rocks', 'crystal structure', 'hardness', 'luster', 'cleavage',
                'igneous rocks', 'sedimentary rocks', 'metamorphic rocks', 'rock cycle',
                'fossils', 'gemstones', 'ore minerals', 'economic minerals'
            },

            "7.19 Sources of energy": {
                'energy sources', 'fossil fuels', 'coal', 'petroleum', 'natural gas',
                'renewable energy', 'solar energy', 'wind energy', 'hydro energy',
                'biomass', 'geothermal', 'nuclear energy', 'energy conservation',
                'energy efficiency', 'sustainable development'
            },

            # ==========================================
            # GRADE 8 - Advanced Basic Concepts
            # ==========================================
            "8.1 Importance of microorganisms": {
                'microorganisms', 'bacteria', 'fungi', 'protozoa', 'viruses', 'algae',
                'beneficial microorganisms', 'harmful microorganisms', 'fermentation',
                'antibiotics', 'vaccines', 'decomposition', 'food preservation', 'biotechnology'
            },

            "8.2 Animal classification": {
                'animal kingdom', 'phylum', 'class', 'order', 'family', 'genus', 'species',
                'vertebrates', 'invertebrates', 'chordates', 'non-chordates', 'mammals',
                'birds', 'reptiles', 'amphibians', 'fish', 'arthropods', 'mollusks', 'annelids'
            },

            "8.3 Diversity and functions of plant parts": {
                'plant parts', 'root system', 'shoot system', 'leaf structure', 'stomata',
                'vascular tissues', 'xylem', 'phloem', 'photosynthesis', 'respiration',
                'transpiration', 'tropism', 'hormones', 'auxins', 'gibberellins', 'abscisic acid'
            },

            "8.4 Properties of matter": {
                'states of matter', 'solid', 'liquid', 'gas', 'plasma', 'physical properties',
                'chemical properties', 'density', 'solubility', 'boiling point', 'melting point',
                'viscosity', 'surface tension', 'diffusion', 'osmosis', 'brownian motion'
            },

            "8.5 Sound": {
                'sound', 'wave motion', 'longitudinal waves', 'compression', 'rarefaction',
                'frequency', 'wavelength', 'amplitude', 'pitch', 'loudness', 'decibel',
                'speed of sound', 'echo', 'reverberation', 'resonance', 'musical instruments'
            },

            "8.6 Magnets": {
                'magnetism', 'magnetic field', 'magnetic flux', 'electromagnet', 'solenoid',
                'magnetic domains', 'ferromagnetic', 'paramagnetic', 'diamagnetic',
                'compass', 'earth magnetism', 'magnetic poles', 'electromagnetic induction'
            },

            "8.7 Measurements associated with electricity": {
                'electric current', 'voltage', 'resistance', 'ammeter', 'voltmeter', 'ohmmeter',
                'multimeter', 'electric power', 'electric energy', 'joule', 'watt', 'kilowatt hour',
                'electric circuit', 'series circuit', 'parallel circuit', 'fuse', 'circuit breaker'
            },

            "8.8 Changes in matter": {
                'physical changes', 'chemical changes', 'reversible changes', 'irreversible changes',
                'melting', 'boiling', 'evaporation', 'condensation', 'freezing', 'sublimation',
                'chemical reaction', 'reactants', 'products', 'endothermic', 'exothermic',
                'catalyst', 'enzymes', 'rate of reaction'
            },

            "8.9 Human organ systems": {
                'organ systems', 'digestive system', 'respiratory system', 'circulatory system',
                'nervous system', 'endocrine system', 'excretory system', 'skeletal system',
                'muscular system', 'reproductive system', 'immune system', 'organs', 'tissues'
            },

            "8.10 Electricity": {
                'electricity', 'electric charge', 'static electricity', 'current electricity',
                'electric circuit', 'battery', 'cell', 'switch', 'conductor', 'insulator',
                'semiconductor', 'resistance', 'ohms law', 'power', 'energy', 'electrical safety'
            },

            "8.11 Main biological processes in plants": {
                'photosynthesis', 'respiration', 'transpiration', 'absorption', 'translocation',
                'turgor pressure', 'plasmolysis', 'osmosis', 'active transport', 'diffusion',
                'guttation', 'wilting', 'stomatal movement', 'plant hormones', 'tropisms'
            },

            "8.12 Life cycle of living organism": {
                'life cycle', 'reproduction', 'asexual reproduction', 'sexual reproduction',
                'gametes', 'fertilization', 'embryo', 'gestation', 'birth', 'growth', 'development',
                'puberty', 'adolescence', 'adulthood', 'aging', 'death', 'metamorphosis'
            },

            "8.13 Food preservation": {
                'food preservation', 'microorganisms', 'bacteria', 'fungi', 'spoilage',
                'pasteurization', 'sterilization', 'canning', 'freezing', 'drying', 'salting',
                'pickling', 'smoking', 'irradiation', 'food additives', 'nutrient loss'
            },

            "8.14 Phenomena and exploration associated with solar system": {
                'solar system', 'sun', 'planets', 'mercury', 'venus', 'earth', 'mars', 'jupiter',
                'saturn', 'uranus', 'neptune', 'pluto', 'asteroids', 'comets', 'meteoroids',
                'moon', 'phases of moon', 'eclipse', 'telescope', 'space exploration'
            },

            "8.15 Natural disasters": {
                'natural disasters', 'earthquake', 'volcano', 'tsunami', 'flood', 'drought',
                'landslide', 'cyclone', 'tornado', 'wildfire', 'avalanche', 'disaster management',
                'preparedness', 'mitigation', 'response', 'recovery', 'tectonic plates'
            },

            # ==========================================
            # GRADE 9 - Advanced Intermediate Concepts
            # ==========================================
            "9.1 Applications of micro organisms": {
                'biotechnology', 'genetic engineering', 'recombinant dna', 'cloning',
                'fermentation', 'antibiotics', 'vaccines', 'yeast', 'bacteria', 'enzymes',
                'industrial microbiology', 'food technology', 'medicine', 'agriculture'
            },

            "9.2 Eye and Ear": {
                'human eye', 'vision', 'cornea', 'lens', 'retina', 'optic nerve', 'blind spot',
                'accommodation', 'near point', 'far point', 'myopia', 'hyperopia', 'astigmatism',
                'human ear', 'hearing', 'outer ear', 'middle ear', 'inner ear', 'cochlea',
                'auditory nerve', 'balance', 'equilibrium', 'sound localization'
            },

            "9.3 Nature and properties of matter": {
                'atom', 'nucleus', 'protons', 'neutrons', 'electrons', 'atomic number',
                'mass number', 'isotopes', 'electronic configuration', 'valence electrons',
                'periodic table', 'elements', 'compounds', 'mixtures', 'chemical bonding'
            },

            "9.4 Basic components associated with force": {
                'force', 'contact force', 'non-contact force', 'gravity', 'friction',
                'tension', 'normal force', 'applied force', 'resultant force', 'equilibrium',
                'newton laws', 'inertia', 'momentum', 'impulse', 'work', 'energy', 'power'
            },

            "9.5 Pressure exerted by solid": {
                'pressure', 'force', 'area', 'atmospheric pressure', 'barometer', 'manometer',
                'pascal principle', 'hydraulic machines', 'buoyancy', 'archimedes principle',
                'density', 'relative density', 'specific gravity', 'fluid pressure', 'thrust'
            },

            "9.6 Human circulatory system": {
                'heart', 'blood vessels', 'arteries', 'veins', 'capillaries', 'blood',
                'plasma', 'red blood cells', 'white blood cells', 'platelets', 'hemoglobin',
                'circulation', 'pulmonary circulation', 'systemic circulation', 'blood pressure',
                'pulse', 'heartbeat', 'cardiac cycle', 'valves', 'chambers'
            },

            "9.7 Plant growth substances": {
                'plant hormones', 'auxins', 'gibberellins', 'cytokinins', 'abscisic acid',
                'ethylene', 'phototropism', 'geotropism', 'apical dominance', 'seed germination',
                'fruit ripening', 'abscission', 'dormancy', 'plant growth regulators'
            },

            "9.8 Support and movements of organisms": {
                'skeleton', 'bones', 'joints', 'cartilage', 'ligaments', 'tendons', 'muscles',
                'voluntary muscles', 'involuntary muscles', 'skeletal muscles', 'smooth muscles',
                'cardiac muscles', 'movement', 'locomotion', 'support', 'protection', 'leverage'
            },

            "9.9 The evolutionary process": {
                'evolution', 'darwin', 'natural selection', 'adaptation', 'variation',
                'inheritance', 'genetics', 'mutation', 'speciation', 'fossil record',
                'comparative anatomy', 'embryology', 'biogeography', 'molecular biology'
            },

            "9.10 Electrolysis": {
                'electrolysis', 'electrolyte', 'electrode', 'anode', 'cathode', 'ions',
                'oxidation', 'reduction', 'electrolysis of water', 'electroplating',
                'extraction of metals', 'faraday laws', 'coulomb', 'equivalent weight'
            },

            "9.11 Density": {
                'density', 'mass', 'volume', 'specific gravity', 'flotation', 'buoyancy',
                'archimedes principle', 'sink', 'float', 'neutral buoyancy', 'relative density',
                'hydrometer', 'lactometer', 'measurement techniques', 'applications'
            },

            "9.12 Bio diversity": {
                'biodiversity', 'species diversity', 'genetic diversity', 'ecosystem diversity',
                'endemic species', 'threatened species', 'extinction', 'conservation',
                'national parks', 'biosphere reserves', 'sustainable development', 'habitat loss'
            },

            "9.13 Artificial environment and green concept": {
                'environment', 'natural environment', 'artificial environment', 'pollution',
                'air pollution', 'water pollution', 'soil pollution', 'noise pollution',
                'green technology', 'sustainable living', 'recycling', 'waste management',
                'eco-friendly', 'carbon footprint', 'renewable resources'
            },

            "9.14 Reflection refraction of waves": {
                'wave', 'reflection', 'refraction', 'diffraction', 'interference', 'polarization',
                'optical phenomena', 'mirrors', 'lenses', 'prisms', 'optical instruments',
                'ray diagrams', 'focal point', 'focal length', 'magnification', 'image formation'
            },

            "9.15 Simple machines": {
                'simple machines', 'lever', 'pulley', 'wheel and axle', 'inclined plane',
                'wedge', 'screw', 'mechanical advantage', 'velocity ratio', 'efficiency',
                'work input', 'work output', 'friction', 'load', 'effort', 'fulcrum'
            },

            "9.16 Nano technology and its applications": {
                'nanotechnology', 'nanoparticles', 'nanomaterials', 'nano scale', 'properties',
                'applications', 'medicine', 'electronics', 'materials science', 'environmental',
                'energy', 'textiles', 'cosmetics', 'food technology', 'sensors'
            },

            "9.17 Lightning accidents": {
                'lightning', 'thunderstorm', 'electric discharge', 'lightning conductor',
                'grounding', 'electrical safety', 'fuse', 'circuit breaker', 'insulation',
                'electrocution', 'prevention', 'first aid', 'storm safety'
            },

            "9.18 Natural Disasters": {
                'natural disasters', 'preparedness', 'mitigation', 'response', 'recovery',
                'risk assessment', 'emergency management', 'disaster cycle', 'vulnerability',
                'resilience', 'community preparedness', 'early warning systems'
            },

            "9.19 Sustainable use of natural resources": {
                'natural resources', 'renewable resources', 'non-renewable resources',
                'sustainable development', 'resource conservation', 'water management',
                'forest management', 'mineral resources', 'energy resources', 'biodiversity',
                'environmental impact', 'carrying capacity', 'resource depletion'
            },

            # ==========================================
            # GRADE 10 - Advanced Concepts
            # ==========================================
            "10.1 Chemical basis of life": {
                'carbon', 'hydrogen', 'oxygen', 'nitrogen', 'sulphur', 'phosphorous',
                'biological molecules', 'carbohydrates', 'proteins', 'lipids', 'nucleic acids',
                'amino acids', 'enzymes', 'fatty acids', 'glycerol', 'dna', 'rna',
                'minerals', 'vitamins', 'macronutrients', 'micronutrients', 'water',
                'inorganic compounds', 'organic compounds', 'metabolism', 'homeostasis'
            },

            "10.2 Motion in a straight": {
                'motion', 'displacement', 'velocity', 'acceleration', 'uniform motion',
                'non-uniform motion', 'equations of motion', 'projectile motion',
                'free fall', 'newton laws', 'inertia', 'momentum', 'impulse', 'force'
            },

            "10.3 Structure of matter": {
                'atom', 'nucleus', 'protons', 'neutrons', 'electrons', 'atomic number',
                'mass number', 'isotopes', 'electronic configuration', 'energy levels',
                'periodic table', 'periods', 'groups', 'metals', 'non-metals', 'metalloids',
                'valency', 'chemical bonding', 'ionic bond', 'covalent bond'
            },

            "10.4 Newton's laws of motion": {
                'newton first law', 'newton second law', 'newton third law', 'inertia',
                'force', 'mass', 'acceleration', 'action-reaction', 'momentum', 'impulse',
                'conservation of momentum', 'friction', 'gravitational force', 'normal force'
            },

            "10.5 Friction": {
                'friction', 'static friction', 'kinetic friction', 'rolling friction',
                'advantages of friction', 'disadvantages of friction', 'reducing friction',
                'lubrication', 'ball bearings', 'air cushion', 'streamlining', 'fluid friction'
            },

            "10.6 Structure and functions of the plant and animal cell": {
                'cell theory', 'cell organelles', 'plasma membrane', 'nucleus', 'mitochondria',
                'ribosomes', 'endoplasmic reticulum', 'golgi complex', 'lysosomes', 'vacuoles',
                'cell wall', 'chloroplasts', 'centrioles', 'cilia', 'flagella', 'mitosis', 'meiosis'
            },

            "10.7 Quantification of elements and compounds": {
                'mole concept', 'avogadro number', 'molecular mass', 'molar mass',
                'empirical formula', 'molecular formula', 'percentage composition',
                'stoichiometry', 'limiting reactant', 'yield', 'concentration', 'molarity'
            },

            "10.8 Characteristics of living organisms": {
                'living organisms', 'characteristics of life', 'movement', 'respiration',
                'nutrition', 'irritability', 'growth', 'reproduction', 'excretion', 'adaptation',
                'homeostasis', 'metabolism', 'organization', 'heredity', 'evolution'
            },

            "10.9 Resultant force": {
                'force', 'vector', 'scalar', 'resultant force', 'components of force',
                'parallelogram law', 'triangle law', 'resolution of forces', 'equilibrium',
                'tension', 'compression', 'shear force', 'moment', 'torque', 'lever'
            },

            "10.10 Chemical bonds": {
                'chemical bonds', 'ionic bond', 'covalent bond', 'metallic bond',
                'electronegativity', 'bond length', 'bond energy', 'polar bond', 'non-polar bond',
                'coordinate bond', 'hydrogen bond', 'van der waals forces', 'hybridization'
            },

            "10.11 Turning effect of a force": {
                'moment of force', 'torque', 'lever', 'fulcrum', 'clockwise moment',
                'anticlockwise moment', 'principle of moments', 'center of gravity',
                'equilibrium', 'stable equilibrium', 'unstable equilibrium', 'conditions for equilibrium'
            },

            "10.12 Equilibrium of forces": {
                'equilibrium', 'static equilibrium', 'dynamic equilibrium', 'translational equilibrium',
                'rotational equilibrium', 'couple', 'resultant force', 'net torque', 'pivot',
                'stable equilibrium', 'unstable equilibrium', 'conditions for equilibrium'
            },

            "10.13 Biophere": {
                'biosphere', 'ecosystem', 'biome', 'biotic factors', 'abiotic factors',
                'producers', 'consumers', 'decomposers', 'food chain', 'food web',
                'trophic levels', 'energy flow', 'nutrient cycle', 'carbon cycle', 'water cycle',
                'nitrogen cycle', 'ecological balance', 'biodiversity'
            },

            "10.14 Continuity of life": {
                'reproduction', 'asexual reproduction', 'sexual reproduction', 'gametes',
                'fertilization', 'meiosis', 'mitosis', 'chromosomes', 'genes', 'dna',
                'inheritance', 'variation', 'genotype', 'phenotype', 'monohybrid cross',
                'dihybrid cross', 'punnett square', 'sex determination'
            },

            "10.15 Hydrostatic pressure and its applications": {
                'hydrostatic pressure', 'atmospheric pressure', 'gauge pressure', 'absolute pressure',
                'pascal principle', 'hydraulic machines', 'hydraulic lift', 'hydraulic brake',
                'barometer', 'manometer', 'buoyancy', 'archimedes principle', 'density',
                'specific gravity', 'flotation', 'submarine', 'hot air balloon'
            },

            "10.16 Changes in matter": {
                'physical changes', 'chemical changes', 'reversible changes', 'irreversible changes',
                'endothermic changes', 'exothermic changes', 'rate of reaction', 'catalyst',
                'activation energy', 'collision theory', 'surface area', 'temperature', 'concentration',
                'pressure', 'light', 'nature of reactants', 'state of reactants'
            },

            "10.17 Rate of Reactions": {
                'rate of reaction', 'reaction rate', 'average rate', 'instantaneous rate',
                'factors affecting rate', 'temperature', 'concentration', 'catalyst', 'surface area',
                'pressure', 'light', 'nature of reactants', 'measurement of rate', 'graphical methods',
                'collision theory', 'activation energy', 'transition state', 'catalyst mechanism'
            },

            "10.18 Work energy and power": {
                'work', 'energy', 'kinetic energy', 'potential energy', 'mechanical energy',
                'conservation of energy', 'power', 'efficiency', 'joule', 'watt', 'horsepower',
                'work-energy theorem', 'elastic potential energy', 'gravitational potential energy',
                'transformation of energy', 'renewable energy', 'non-renewable energy'
            },

            "10.19 Current electricity": {
                'electric current', 'electric charge', 'coulomb', 'ampere', 'voltage', 'volt',
                'resistance', 'ohm', 'ohms law', 'power', 'watt', 'electrical energy', 'joule',
                'series circuit', 'parallel circuit', 'equivalent resistance', 'internal resistance',
                'potentiometer', 'wheatstone bridge', 'kirchhoff laws', 'superconductivity'
            },

            "10.20 Inheritance": {
                'inheritance', 'heredity', 'genetics', 'gregor mendel', 'traits', 'characters',
                'dominant', 'recessive', 'allele', 'homozygous', 'heterozygous', 'genotype',
                'phenotype', 'monohybrid cross', 'dihybrid cross', 'test cross', 'back cross',
                'incomplete dominance', 'codominance', 'multiple alleles', 'sex linked inheritance',
                'chromosomal aberrations', 'mutation', 'variation', 'evolution'
            },

            # ==========================================
            # GRADE 11 - Advanced Level Concepts
            # ==========================================
            "11.1 Living tissues": {
                'tissues', 'epithelial tissue', 'connective tissue', 'muscular tissue',
                'nervous tissue', 'meristematic tissue', 'permanent tissue', 'parenchyma',
                'collenchyma', 'sclerenchyma', 'xylem', 'phloem', 'dermal tissue',
                'vascular tissue', 'ground tissue', 'organ systems', 'histology'
            },

            "11.2 Photosynthesis": {
                'photosynthesis', 'light reaction', 'dark reaction', 'calvin cycle',
                'photosystems', 'chlorophyll', 'carotenoids', 'photophosphorylation',
                'cyclic photophosphorylation', 'non-cyclic photophosphorylation',
                'nadph', 'atp', 'rubisco', 'carbon fixation', 'photorespiration',
                'c4 pathway', 'cam pathway', 'factors affecting photosynthesis'
            },

            "11.3 Mixtures": {
                'mixtures', 'homogeneous mixtures', 'heterogeneous mixtures', 'solutions',
                'saturated solution', 'unsaturated solution', 'supersaturated solution',
                'solubility', 'solubility curve', 'factors affecting solubility', 'concentration',
                'molarity', 'molality', 'normality', 'dilution', 'colloids', 'suspensions',
                'emulsions', 'tyndall effect', 'brownian motion'
            },

            "11.4 Waves and their applications": {
                'waves', 'transverse waves', 'longitudinal waves', 'electromagnetic waves',
                'mechanical waves', 'wave equation', 'speed of wave', 'frequency', 'wavelength',
                'amplitude', 'period', 'phase', 'interference', 'diffraction', 'polarization',
                'reflection', 'refraction', 'dispersion', 'ultrasound', 'sonar', 'medical imaging',
                'seismic waves', 'radio waves', 'microwaves', 'infrared', 'visible light', 'ultraviolet',
                'x-rays', 'gamma rays'
            },

            "11.5 Geometrical Optics": {
                'reflection', 'laws of reflection', 'plane mirror', 'spherical mirrors',
                'concave mirror', 'convex mirror', 'mirror formula', 'magnification',
                'refraction', 'laws of refraction', 'refractive index', 'total internal reflection',
                'optical fiber', 'lenses', 'thin lens formula', 'lens maker formula',
                'power of lens', 'dioptre', 'optical instruments', 'microscope', 'telescope',
                'camera', 'human eye', 'eye defects', 'spectacle correction'
            },

            "11.6 Biological processes in human body": {
                'digestion', 'absorption', 'assimilation', 'egestion', 'respiration', 'breathing',
                'external respiration', 'internal respiration', 'circulation', 'heart', 'blood vessels',
                'blood pressure', 'excretion', 'kidney', 'nephron', 'urine formation',
                'nervous system', 'neurons', 'synapse', 'reflex action', 'endocrine system',
                'hormones', 'homeostasis', 'thermoregulation', 'osmoregulation'
            },

            "11.7 Acids, Bases and Salts": {
                'acids', 'bases', 'salts', 'arrhenius theory', 'bronsted-lowry theory',
                'lewis theory', 'pH', 'pOH', 'ionization constant', 'buffer solutions',
                'salt hydrolysis', 'neutralization', 'titration', 'indicators', 'conductivity',
                'electrolysis', 'strong electrolytes', 'weak electrolytes', 'degree of ionization'
            },

            "11.8 Heat changes Associated with Chemical Reactions": {
                'thermochemistry', 'heat of reaction', 'exothermic reactions', 'endothermic reactions',
                'enthalpy', 'enthalpy change', 'heat of formation', 'heat of combustion',
                'bond energy', 'hess law', 'calorimetry', 'bomb calorimeter', 'specific heat',
                'heat capacity', 'thermochemical equations', 'energy changes in reactions'
            },

            "11.9 Heat": {
                'heat', 'temperature', 'thermal equilibrium', 'specific heat capacity',
                'latent heat', 'heat transfer', 'conduction', 'convection', 'radiation',
                'thermal conductivity', 'newton law of cooling', 'black body radiation',
                'stefan-boltzmann law', 'wien displacement law', 'greenhouse effect'
            },

            "11.10 Power and energy of electric appliances": {
                'electrical power', 'electrical energy', 'power rating', 'energy consumption',
                'kilowatt hour', 'electric meter', 'cost calculation', 'efficiency',
                'power factor', 'domestic wiring', 'safety devices', 'earthing', 'fuse',
                'circuit breaker', 'three phase system', 'electrical appliances'
            },

            "11.11 Electronics": {
                'semiconductors', 'doping', 'n-type', 'p-type', 'p-n junction', 'diode',
                'forward bias', 'reverse bias', 'zener diode', 'transistor', 'amplifier',
                'oscillator', 'logic gates', 'integrated circuits', 'operational amplifier',
                'rectifier', 'filter circuits', 'amplifiers', 'oscillators'
            },

            "11.12 Electrochemistry": {
                'electrochemistry', 'electrochemical cell', 'galvanic cell', 'electrolytic cell',
                'anode', 'cathode', 'electrode potential', 'standard hydrogen electrode',
                'nernst equation', 'cell potential', 'emf', 'electrolysis', 'faraday laws',
                'coulomb', 'equivalent weight', 'primary cells', 'secondary cells', 'fuel cells'
            },

            "11.13 Electromagnetism and electromagnetism induction": {
                'electromagnetism', 'magnetic field', 'magnetic flux', 'faraday law',
                'lenz law', 'induced emf', 'self induction', 'mutual induction', 'transformer',
                'ac generator', 'dc motor', 'back emf', 'eddy currents', 'electromagnetic waves',
                'maxwell equations', 'electromagnetic spectrum', 'applications'
            },

            "11.14 Hydrocarbons and their derivations": {
                'hydrocarbons', 'alkanes', 'alkenes', 'alkynes', 'aromatic hydrocarbons',
                'isomerism', 'structural isomerism', 'stereoisomerism', 'functional groups',
                'alcohol', 'aldehyde', 'ketone', 'carboxylic acid', 'ester', 'amine',
                'halogen compounds', 'polymerization', 'cracking', 'reforming', 'petrochemicals'
            },

            "11.15 Biosphere": {
                'biosphere', 'ecology', 'ecosystem', 'biogeochemical cycles', 'energy flow',
                'food chains', 'food webs', 'trophic levels', 'ecological pyramids',
                'population ecology', 'community ecology', 'succession', 'climax community',
                'biodiversity', 'conservation', 'endangered species', 'national parks',
                'biosphere reserves', 'sustainable development', 'environmental impact assessment'
            }
        }

        # Create a comprehensive set of all scientific terms for keyword extraction
        scientific_terms = set()
        for lesson_terms in lesson_scientific_terms.values():
            scientific_terms.update(lesson_terms)

        # Process question to extract meaningful keywords
        question_lower = question.lower()
        words = re.findall(r'\b[a-zA-Z]{3,}\b', question_lower)
        keywords = []

        # Extract single scientific words
        for word in words:
            if word in scientific_terms or word not in stop_words:
                keywords.append(word)

        # Extract important 2-3 word phrases (scientific concepts)
        phrases_2word = re.findall(r'\b[a-zA-Z]{3,}\s+[a-zA-Z]{3,}\b', question_lower)
        phrases_3word = re.findall(r'\b[a-zA-Z]{3,}\s+[a-zA-Z]{3,}\s+[a-zA-Z]{3,}\b', question_lower)

        # Filter phrases that contain scientific terms
        for phrase in phrases_2word + phrases_3word:
            phrase_words = phrase.split()
            if any(word in scientific_terms for word in phrase_words):
                keywords.append(phrase)

        # Add grade-specific terms if mentioned
        grade_match = re.search(r'grade\s*(\d+)', question_lower)
        if grade_match:
            keywords.append(f"grade {grade_match.group(1)}")

        # Ensure we have at least some keywords for very short questions
        if not keywords and words:
            # Fallback: take first non-stop word
            for word in words:
                if word not in stop_words and len(word) > 3:
                    keywords.append(word)
                    break

        return list(set(keywords))  # Remove duplicates
    
    @lru_cache(maxsize=100)
    def _cached_search_by_keywords(self, keywords_tuple: tuple, grade: str = None) -> tuple:
        """Cached search by keywords to improve performance"""
        keywords = list(keywords_tuple)

        # Search in knowledge base
        search_results = self.kb.search_by_keyword(' '.join(keywords), grade, limit=5)

        results = {
            'found': False,
            'content': [],
            'sources': [],
            'grade': grade
        }

        if search_results:
            results['found'] = True
            for result in search_results:
                file_data = result.get('file_data', {})
                grade_found = result.get('grade', '')
                lesson = file_data.get('metadata', {}).get('lesson', '')

                # Get relevant topics
                topics = file_data.get('topics', [])
                relevant_content = []

                for topic in topics:
                    topic_title = topic.get('title', '')
                    topic_content = topic.get('content', '')

                    # Check if topic is relevant to keywords
                    if any(kw in topic_title.lower() or kw in topic_content.lower() for kw in keywords):
                        relevant_content.append({
                            'topic': topic_title,
                            'content': topic_content[:1500]  # Limit content length
                        })

                if relevant_content:
                    results['content'].extend(relevant_content)
                    results['sources'].append(f"{grade_found} - {lesson}")

        # Also search in lesson files directly if not enough content
        if not results['content'] or len(results['content']) < 2:
            file_results = self._search_lesson_files(keywords, grade)
            if file_results:
                results['found'] = True
                results['content'].extend(file_results['content'])

        return (results['found'], tuple(results['content']), tuple(results['sources']), results['grade'])

    def search_system_data(self, question: str, grade: str = None) -> Dict[str, Any]:
        """Search lessons and short notes for relevant content"""
        keywords = self.extract_keywords(question)
        self.logger.info(f"Searching for keywords: {keywords}")

        # Use cached search for better performance
        found, content_tuple, source_tuple, result_grade = self._cached_search_by_keywords(tuple(keywords), grade)

        return {
            'found': found,
            'content': list(content_tuple),
            'sources': list(source_tuple),
            'grade': result_grade
        }

    def search_system_data_by_lesson(self, question: str, grade: str = None, lesson: str = None) -> Dict[str, Any]:
        """Search content restricted to the selected lesson only"""
        if not lesson:
            # Fallback to general search if no lesson specified
            return self.search_system_data(question, grade)

        keywords = self.extract_keywords(question)
        self.logger.info(f"Searching lesson '{lesson}' for keywords: {keywords}")

        results = {
            'found': False,
            'content': [],
            'sources': [],
            'grade': grade,
            'lesson': lesson
        }

        # Only search in the specified lesson file
        base_path = 'data_input_processed'
        lesson_content = None
        short_notes_content = None

        # Search in lesson file
        if grade:
            lesson_path = os.path.join(base_path, grade, 'lessons')
            if os.path.exists(lesson_path):
                # Find the specific lesson file
                for filename in os.listdir(lesson_path):
                    if filename.endswith('.txt'):
                        lesson_name = filename.replace('.txt', '')
                        if lesson_name.lower() in lesson.lower() or lesson.lower() in lesson_name.lower():
                            file_path = os.path.join(lesson_path, filename)
                            try:
                                with open(file_path, 'r', encoding='utf-8') as f:
                                    lesson_content = f.read()
                                break
                            except Exception as e:
                                self.logger.error(f"Error reading lesson file {file_path}: {str(e)}")

        # Search in short notes file
        if grade:
            notes_path = os.path.join(base_path, grade, 'short notes')
            if os.path.exists(notes_path):
                for filename in os.listdir(notes_path):
                    if filename.endswith('.txt'):
                        lesson_name = filename.replace(' - Short Notes.txt', '')
                        if lesson_name.lower() in lesson.lower() or lesson.lower() in lesson_name.lower():
                            file_path = os.path.join(notes_path, filename)
                            try:
                                with open(file_path, 'r', encoding='utf-8') as f:
                                    short_notes_content = f.read()
                                break
                            except Exception as e:
                                self.logger.error(f"Error reading short notes file {file_path}: {str(e)}")

        # Extract relevant content from the lesson
        if lesson_content or short_notes_content:
            all_content = []
            if lesson_content:
                all_content.append(('lesson', lesson_content))
            if short_notes_content:
                all_content.append(('short_notes', short_notes_content))

            for content_type, content in all_content:
                # Find most relevant sections based on keywords
                paragraphs = content.split('\n\n')
                relevant_paragraphs = []

                for para in paragraphs:
                    if len(para.strip()) < 30:  # Skip very short paragraphs
                        continue

                    # Check if paragraph contains keywords
                    para_lower = para.lower()
                    keyword_matches = sum(1 for kw in keywords if kw.lower() in para_lower)

                    if keyword_matches > 0:
                        relevant_paragraphs.append((keyword_matches, para))

                # Sort by relevance and take top matches
                relevant_paragraphs.sort(key=lambda x: x[0], reverse=True)

                for _, para in relevant_paragraphs[:3]:  # Take top 3 relevant paragraphs
                    if len(para.strip()) > 50:  # Ensure substantial content
                        results['content'].append({
                            'topic': lesson,
                            'content': para[:1200]  # Limit content length
                        })
                        source_type = "Short Notes" if content_type == 'short_notes' else ""
                        results['sources'].append(f"{grade} - {lesson} {source_type}".strip())

            if results['content']:
                results['found'] = True

        return results
    
    def _search_lesson_files(self, keywords: List[str], grade: str = None) -> Dict[str, Any]:
        """Search directly in lesson files with relevance scoring"""
        results = {'content': [], 'sources': []}

        base_path = 'data_input_processed'

        # Determine which grades to search
        if grade:
            grades_to_search = [grade]
        else:
            grades_to_search = [f'Grade {i}' for i in range(6, 12)]

        scored_results = []

        for g in grades_to_search:
            # Search in lessons folder
            lessons_path = os.path.join(base_path, g, 'lessons')
            if os.path.exists(lessons_path):
                for filename in os.listdir(lessons_path):
                    if filename.endswith('.txt'):
                        file_path = os.path.join(lessons_path, filename)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()

                            # Calculate relevance score for this file
                            relevance_score = self._calculate_content_relevance(content, keywords)

                            if relevance_score > 0:
                                # Extract most relevant paragraphs
                                paragraphs = content.split('\n\n')
                                best_paragraph = self._find_most_relevant_paragraph(paragraphs, keywords)

                                if best_paragraph and len(best_paragraph) > 50:
                                    scored_results.append({
                                        'topic': filename.replace('.txt', ''),
                                        'content': best_paragraph[:1000],
                                        'source': f"{g} - {filename.replace('.txt', '')}",
                                        'relevance_score': relevance_score,
                                        'type': 'lesson'
                                    })
                        except Exception as e:
                            self.logger.error(f"Error reading {file_path}: {str(e)}")

            # Search in short notes folder
            notes_path = os.path.join(base_path, g, 'short notes')
            if os.path.exists(notes_path):
                for filename in os.listdir(notes_path):
                    if filename.endswith('.txt'):
                        file_path = os.path.join(notes_path, filename)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()

                            relevance_score = self._calculate_content_relevance(content, keywords)

                            if relevance_score > 0:
                                scored_results.append({
                                    'topic': filename.replace(' - Short Notes.txt', ''),
                                    'content': content[:1500],
                                    'source': f"{g} - {filename.replace('.txt', '')} (Short Notes)",
                                    'relevance_score': relevance_score,
                                    'type': 'short_notes'
                                })
                        except Exception as e:
                            self.logger.error(f"Error reading {file_path}: {str(e)}")

        # Sort by relevance score and take top results
        scored_results.sort(key=lambda x: x['relevance_score'], reverse=True)

        # Return top 3 most relevant results
        for item in scored_results[:3]:
            results['content'].append({
                'topic': item['topic'],
                'content': item['content']
            })
            results['sources'].append(item['source'])

        return results

    def _calculate_content_relevance(self, content: str, keywords: List[str]) -> float:
        """Calculate relevance score for content based on keyword matches"""
        if not content or not keywords:
            return 0.0

        content_lower = content.lower()
        total_score = 0.0

        # Exact keyword matches (highest weight)
        for keyword in keywords:
            if keyword.lower() in content_lower:
                # Give higher score for longer, more specific keywords
                keyword_length = len(keyword.split())
                if keyword_length >= 2:  # Phrase matches
                    total_score += 3.0 * keyword_length
                else:  # Single word matches
                    total_score += 1.0

        # Partial word matches (medium weight)
        for keyword in keywords:
            keyword_words = keyword.split()
            for word in keyword_words:
                if len(word) > 3:  # Only for meaningful words
                    word_count = content_lower.count(word.lower())
                    total_score += 0.5 * word_count

        # Bonus for scientific terms concentration
        scientific_terms = {
            'photosynthesis', 'respiration', 'mitosis', 'meiosis', 'diffusion', 'osmosis',
            'gravity', 'velocity', 'acceleration', 'force', 'energy', 'power', 'work',
            'acid', 'base', 'ph', 'chemical', 'reaction', 'equation', 'atom', 'molecule'
        }

        scientific_matches = sum(1 for term in scientific_terms if term in content_lower)
        total_score += scientific_matches * 0.3

        # Length normalization (prefer substantial content over tiny snippets)
        content_length = len(content.split())
        if content_length < 20:
            total_score *= 0.5  # Penalize very short content
        elif content_length > 100:
            total_score *= 1.2  # Bonus for substantial content

        return total_score

    def _find_most_relevant_paragraph(self, paragraphs: List[str], keywords: List[str]) -> str:
        """Find the most relevant paragraph from a list"""
        if not paragraphs:
            return ""

        scored_paragraphs = []

        for para in paragraphs:
            if len(para.strip()) < 30:  # Skip very short paragraphs
                continue

            relevance = self._calculate_content_relevance(para, keywords)
            scored_paragraphs.append((relevance, para))

        if scored_paragraphs:
            scored_paragraphs.sort(key=lambda x: x[0], reverse=True)
            return scored_paragraphs[0][1]  # Return highest scoring paragraph

        return ""
    
    def generate_answer(self, question: str, system_content: Dict[str, Any]) -> str:
        """Generate concise 25-100 word answer using Gemini based on system data only"""

        # Debug logging
        self.logger.info(f"generate_answer called with system_content keys: {list(system_content.keys()) if isinstance(system_content, dict) else 'Not a dict'}")
        self.logger.info(f"system_content type: {type(system_content)}")

        if not system_content.get('found') or not system_content.get('content'):
            return self._no_data_response(question)

        # Check if this is a quiz/problem generation request - block it
        if self._is_quiz_request(question):
            return "I'm here to answer your science questions and explain concepts. For quizzes and practice questions, please use the Quiz section of the application."

        # Prepare context from system data
        context = self._prepare_context(system_content)
        sources = list(set(system_content.get('sources', [])))[:3]

        if self.model:
            try:
                # Create question-type specific prompt for better matching
                prompt = self._create_question_specific_prompt(question, context)

                response = self.model.generate_content(prompt)
                answer = response.text.strip()

                # Validate answer matches question intent
                if not self._validate_answer_matches_question(answer, question):
                    # Regenerate with more specific prompt if needed
                    prompt = self._create_focused_prompt(question, context)
                    response = self.model.generate_content(prompt)
                    answer = response.text.strip()

                # Validate and enforce word count limits
                answer = self._validate_and_truncate_answer(answer, question, system_content)

                # Format answer with proper educational structure
                answer = self._apply_structured_format(answer, question)

                # Source attribution removed for cleaner answers

                return answer

            except Exception as e:
                self.logger.error(f"Gemini API error: {str(e)}")
                return self._format_basic_answer(question, system_content)
        else:
            return self._format_basic_answer(question, system_content)
    
    def _prepare_context(self, system_content: Dict[str, Any]) -> str:
        """Prepare context from system content"""
        context_parts = []
        for item in system_content.get('content', [])[:5]:
            topic = item.get('topic', 'Unknown Topic')
            content = item.get('content', '')
            context_parts.append(f"**{topic}:**\n{content}")
        
        return "\n\n".join(context_parts)
    
    def _format_basic_answer(self, question: str, system_content: Dict[str, Any]) -> str:
        """Format answer without Gemini (basic mode)"""
        answer_parts = ["Based on your textbook materials:\n"]
        
        for item in system_content.get('content', [])[:3]:
            topic = item.get('topic', '')
            content = item.get('content', '')
            
            if topic:
                answer_parts.append(f"📖 **{topic}:**")
            answer_parts.append(content[:800])
            answer_parts.append("")
        
        # Source attribution removed for cleaner answers
        return "\n".join(answer_parts)
    
    def _count_words(self, text: str) -> int:
        """Count words in text, excluding markdown symbols"""
        # Remove markdown formatting and extra whitespace
        clean_text = re.sub(r'\*\*|\*|📚|💡|❌|✅|⚠️|#', '', text)
        words = clean_text.strip().split()
        return len(words)

    def _validate_and_truncate_answer(self, answer: str, question: str, system_content: Dict[str, Any]) -> str:
        """Validate answer word count and truncate if necessary"""
        word_count = self._count_words(answer)

        # If within acceptable range, return as-is
        if 25 <= word_count <= 100:
            return answer

        # If too short, try to expand with basic formatting
        if word_count < 25:
            return self._expand_answer(answer, question, system_content)

        # If too long, truncate intelligently
        if word_count > 100:
            return self._truncate_answer(answer, question, system_content)

        return answer

    def _expand_answer(self, answer: str, question: str, system_content: Dict[str, Any]) -> str:
        """Expand short answers to meet minimum word count"""
        # Try to get additional relevant content
        content_items = system_content.get('content', [])
        if content_items:
            # Add a key point or example if available
            primary_content = content_items[0].get('content', '')
            sentences = re.split(r'[.!?]+', primary_content)
            key_sentences = [s.strip() for s in sentences if s.strip() and len(s.split()) > 3][:2]

            if key_sentences and self._count_words(answer + ' '.join(key_sentences)) <= 100:
                expanded = answer
                if not answer.endswith('.'):
                    expanded += '.'
                expanded += ' ' + ' '.join(key_sentences) + '.'
                return expanded

        return answer  # Return original if expansion not possible

    def _truncate_answer(self, answer: str, question: str, system_content: Dict[str, Any]) -> str:
        """Intelligently truncate long answers to meet word limit"""
        words = answer.split()
        target_words = 85  # Leave room for source attribution

        if len(words) <= target_words:
            return answer

        # Try to truncate at sentence boundaries
        sentences = re.split(r'([.!?])', answer)
        truncated = ""
        word_count = 0

        for i in range(0, len(sentences) - 1, 2):
            sentence = sentences[i] + (sentences[i + 1] if i + 1 < len(sentences) else '')
            sentence_words = sentence.split()

            if word_count + len(sentence_words) > target_words:
                break

            truncated += sentence
            word_count += len(sentence_words)

        # Ensure we have at least a minimal answer
        if word_count < 20:
            truncated = ' '.join(words[:target_words])

        # Clean up and add ellipsis if truncated
        truncated = truncated.strip()
        if not truncated.endswith(('.', '!', '?')):
            truncated += '...'

        return truncated

    def _is_quiz_request(self, question: str) -> bool:
        """Check if question is requesting quiz/problem generation"""
        quiz_indicators = [
            'create quiz', 'make quiz', 'generate quiz', 'quiz me',
            'give me questions', 'create questions', 'make questions',
            'generate questions', 'practice questions', 'test questions',
            'exam questions', 'question for', 'questions about',
            'prepare quiz', 'quiz on', 'test me on'
        ]
        question_lower = question.lower()
        return any(indicator in question_lower for indicator in quiz_indicators)

    def _create_question_specific_prompt(self, question: str, context: str) -> str:
        """Create prompt tailored to question type for better answer matching"""
        question_lower = question.lower()

        base_prompt = f"""You are a science tutor for Sri Lankan students. Answer using ONLY this textbook context:

{context}

QUESTION: {question}

REQUIREMENTS:
- Answer must directly address the question asked
- Use 25-100 words only
- Be educational and clear for students"""

        # Question-type specific instructions
        if question_lower.startswith(('what is', 'define', 'definition of')):
            return base_prompt + """
- Start with a clear definition
- Include 2-3 key characteristics
- Give a simple example
- Focus on the concept definition"""

        elif any(phrase in question_lower for phrase in ['how does', 'how do', 'process of', 'steps']):
            return base_prompt + """
- Explain the process step by step
- Number the main steps clearly
- Include what happens at the end
- Use simple sequential language"""

        elif question_lower.startswith(('why does', 'why do', 'reason', 'cause')):
            return base_prompt + """
- Explain the scientific reason
- Include the underlying principle
- Give evidence or explanation
- Connect cause to effect clearly"""

        elif any(word in question_lower for word in ['difference', 'compare', 'contrast']):
            return base_prompt + """
- Clearly state the main differences
- Compare key characteristics
- Use bullet points for clarity
- Give a practical example"""

        elif any(word in question_lower for word in ['explain', 'describe']):
            return base_prompt + """
- Provide clear explanation
- Break down complex ideas
- Use simple examples
- Maintain logical flow"""

        else:
            return base_prompt + """
- Give direct, focused answer
- Include key facts from context
- Use educational structure
- Stay relevant to question"""

    def _validate_answer_matches_question(self, answer: str, question: str) -> bool:
        """Validate that answer actually addresses the question asked"""
        if not answer or len(answer.strip()) < 10:
            return False

        # Extract key concepts from question and answer
        question_keywords = set(self.extract_keywords(question))
        answer_keywords = set(self.extract_keywords(answer))

        # Answer must contain at least one key question concept
        concept_overlap = len(question_keywords & answer_keywords)

        # For definition questions, check if answer starts appropriately
        question_lower = question.lower()
        if question_lower.startswith(('what is', 'define')):
            answer_lower = answer.lower()
            # Should contain definition-like language
            definition_indicators = ['is', 'refers to', 'means', 'defined as']
            has_definition = any(indicator in answer_lower for indicator in definition_indicators)

        # For process questions, check for sequential language
        elif any(word in question_lower for word in ['how', 'process', 'steps']):
            sequential_indicators = ['first', 'then', 'next', 'after', 'finally', 'step']
            has_sequence = any(indicator in answer.lower() for indicator in sequential_indicators)

        # Basic validation: has some conceptual overlap and reasonable length
        return concept_overlap >= 1 and 20 <= self._count_words(answer) <= 120

    def _create_focused_prompt(self, question: str, context: str) -> str:
        """Create more focused prompt when initial answer doesn't match"""
        return f"""SCIENCE TUTOR - DIRECT ANSWER REQUIRED

Using ONLY this textbook information:
{context}

Student asked: "{question}"

INSTRUCTIONS:
- Answer this specific question directly
- Do not add extra information
- Use 30-80 words
- Focus only on what was asked
- Be clear and educational

DIRECT ANSWER:"""

    def _apply_structured_format(self, answer: str, question: str) -> str:
        """Apply proper educational formatting to answer"""
        if not answer or answer.strip() == "":
            return answer

        question_lower = question.lower()
        formatted_answer = answer.strip()

        # Add structure for definition questions
        if question_lower.startswith(('what is', 'define')) and 'definition' not in formatted_answer.lower():
            # Add definition header if missing
            lines = formatted_answer.split('\n')
            if len(lines) > 0 and not lines[0].upper().startswith(('DEFINITION', 'EXPLANATION')):
                formatted_answer = f"**Definition:** {formatted_answer}"

        # Add structure for process questions
        elif any(word in question_lower for word in ['how', 'process', 'steps']):
            if 'step' not in formatted_answer.lower() and 'process' not in formatted_answer.lower():
                # Try to identify and number steps
                sentences = re.split(r'[.!?]+', formatted_answer)
                if len(sentences) >= 3:
                    formatted_answer = "**Process:**\n" + "\n".join(f"• {s.strip()}" for s in sentences[:4] if s.strip())

        # Ensure clean formatting
        formatted_answer = re.sub(r'\n{3,}', '\n\n', formatted_answer)  # Max 2 consecutive newlines
        formatted_answer = re.sub(r'^\s*[-*]\s*', '• ', formatted_answer, flags=re.MULTILINE)  # Standardize bullets

        return formatted_answer

    def _create_educational_template(self, question: str) -> str:
        """Create educational answer template based on question type"""
        question_lower = question.lower()

        # Identify question type and create appropriate template
        if any(word in question_lower for word in ['what is', 'define', 'definition']):
            return """DEFINITION: [Clear, simple definition]

KEY POINTS:
• [Point 1]
• [Point 2]
• [Point 3]

EXAMPLE: [Simple real-world example]"""

        elif any(word in question_lower for word in ['how does', 'how do', 'process', 'work']):
            return """EXPLANATION: [Step-by-step process]

KEY STEPS:
• [Step 1]
• [Step 2]
• [Step 3]

EXAMPLE: [Practical example]"""

        elif any(word in question_lower for word in ['why does', 'why do', 'reason', 'cause']):
            return """REASON: [Clear explanation]

KEY FACTORS:
• [Factor 1]
• [Factor 2]

EXAMPLE: [Illustrative case]"""

        elif any(word in question_lower for word in ['difference', 'compare', 'contrast']):
            return """MAIN DIFFERENCES:
• [Concept A]: [Key characteristic]
• [Concept B]: [Key characteristic]

KEY POINTS:
• [Point 1]
• [Point 2]

EXAMPLE: [Comparison example]"""

        else:
            # Default educational template
            return """EXPLANATION: [Clear, direct answer]

KEY POINTS:
• [Important point 1]
• [Important point 2]
• [Important point 3]

EXAMPLE: [Simple illustration]"""

    def _no_data_response(self, question: str) -> str:
        """Response when no relevant data found - keep within word limits"""
        return """I couldn't find information about your question in the textbook materials. This topic might be outside the current syllabus or covered in a different grade level.

Suggestions:
• Try rephrasing your question
• Check if you've selected the correct grade
• Ask about specific science topics from your lessons

Would you like help with another science topic?"""
    
    def chat(self, question: str, grade: str = None, lesson: str = None) -> Dict[str, Any]:
        """Main chat function - process question and return answer (lesson optional)"""
        self.logger.info(f"Processing question: {question} (Grade: {grade}, Lesson: {lesson})")

        # Choose search method based on whether lesson is provided
        if lesson and lesson.strip():
            # Use lesson-specific search when lesson is provided
            search_results = self.search_system_data_by_lesson(question, grade, lesson)
            lesson_restricted = True
        else:
            # Fall back to general search when lesson is not provided
            search_results = self.search_system_data(question, grade)
            lesson_restricted = False

        # Generate answer based on found content
        answer = self.generate_answer(question, search_results)

        result = {
            'success': True,
            'answer': answer,
            'found_in_system': search_results.get('found', False),
            'sources': list(set(search_results.get('sources', [])))[:3],
            'grade': grade,
            'lesson_restricted': lesson_restricted
        }

        if lesson and lesson.strip():
            result['lesson'] = lesson

        return result

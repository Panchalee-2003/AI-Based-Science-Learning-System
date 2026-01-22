# AI-Based Science Learning System for Grades 6-11

This is a comprehensive AI-based learning system designed for Sri Lankan science education (Grades 6-11). The system provides adaptive learning experiences with quizzes, model papers, short notes, and conversational Q&A, while continuously improving through student interaction data analysis.

## Features

### Core Learning Features
- **Interactive Q&A**: Conversational AI for answering science questions
- **Adaptive Quizzes**: Dynamic quiz generation with difficulty adjustment
- **Model Papers**: Generate practice papers for exams
- **Short Notes**: AI-generated study materials
- **Practical Activities**: Science experiment suggestions

### AI Learning Architecture
- **Data Collection**: Comprehensive logging of student interactions
- **Performance Analysis**: Real-time analysis of learning patterns and misconceptions
- **Adaptive Learning**: Difficulty adjustment based on student performance
- **Batch Retraining**: Periodic model improvement using aggregated data
- **Misconception Detection**: Identify and address common learning errors

### Technical Features
- **Modular Design**: Clean separation of concerns with independent modules
- **Database Storage**: SQLite-based storage for interactions and analytics
- **RESTful API**: Full API for frontend integration
- **Batch Processing**: Automated retraining workflows
- **Performance Monitoring**: Comprehensive analytics and reporting

## System Architecture

### Modules

1. **Knowledge Base** (`modules/knowledge_base.py`)
   - Manages processed science curriculum data
   - Provides search and retrieval functionality

2. **Database Manager** (`modules/database_manager.py`)
   - Handles all database operations
   - Stores student interactions, quiz results, and analytics

3. **Interaction Logger** (`modules/interaction_logger.py`)
   - Logs all student interactions
   - Detects misconceptions in real-time

4. **Performance Analyzer** (`modules/performance_analyzer.py`)
   - Analyzes student performance patterns
   - Identifies weak topics and common misconceptions

5. **Retrainer** (`modules/retrainer.py`)
   - Manages periodic model retraining
   - Implements batch learning cycles

6. **Adaptive Features**
   - Dynamic difficulty adjustment
   - Personalized recommendations
   - Performance-based content adaptation

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-science-learning-system
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize database**
   ```bash
   python -c "from modules.database_manager import DatabaseManager; db = DatabaseManager()"
   ```

## Usage

### Starting the Server

```bash
python api_server.py
```

The API will be available at `http://localhost:5001`

### Batch Retraining

Run periodic retraining to improve the AI model:

```bash
python batch_retrain.py
```

### API Endpoints

#### Learning Features
- `GET /api/grades` - Get available grades
- `GET /api/lessons/{grade}` - Get lessons for a grade
- `POST /api/search` - Search content
- `POST /api/session/start` - Start teaching session
- `POST /api/quiz/generate` - Generate quiz
- `POST /api/quiz/evaluate` - Evaluate quiz answers

#### Analytics & Adaptation
- `GET /api/analytics/student/{student_id}` - Student performance analytics
- `GET /api/analytics/topic` - Topic performance analytics
- `GET /api/adaptive/difficulty` - Get adaptive difficulty
- `GET /api/adaptive/recommendations/{student_id}` - Personalized recommendations

#### Retraining System
- `GET /api/retraining/check` - Check if retraining needed
- `POST /api/retraining/run` - Trigger retraining
- `GET /api/retraining/history` - Get retraining history

## Data Collection & Privacy

### What Data is Collected
- Student interactions (questions, answers, time spent)
- Quiz performance and answers
- Search queries and content access
- Note-taking activities
- Performance metrics and misconceptions

### Data Usage
- **Real-time**: Adaptive difficulty and recommendations
- **Batch Analysis**: Identify weak topics and misconceptions
- **Model Improvement**: Periodic retraining for better AI responses
- **Analytics**: Generate insights for educational improvement

### Privacy Measures
- No personal information stored beyond student IDs
- All data aggregated for analysis
- No real-time model training (only batch cycles)
- Data retention policies configurable

## AI Learning Architecture

### Initial Training
- System trained on developer-provided structured datasets
- Knowledge base built from Sri Lankan science curriculum
- Initial model fine-tuned for educational content

### Continuous Learning
1. **Data Collection**: All interactions logged to database
2. **Analysis**: Performance patterns and misconceptions identified
3. **Aggregation**: Data prepared for batch processing
4. **Retraining**: Model updated with new insights
5. **Deployment**: Improved model deployed for better learning

### Safety & Stability
- **No Real-time Training**: Prevents model drift during student use
- **Controlled Retraining**: Batch cycles ensure stability
- **Academic Accuracy**: All improvements maintain educational correctness
- **Performance Monitoring**: Continuous validation of improvements

## Configuration

### Environment Variables
```bash
DATABASE_PATH=database/learning_system.db
MODEL_PATH=models/
LOG_LEVEL=INFO
```

### Retraining Schedule
Configure automated retraining in `batch_retrain.py`:
```python
MIN_INTERACTIONS = 1000  # Minimum interactions before retraining
DAYS_SINCE_LAST = 30     # Maximum days between retraining
```

## Development

### Project Structure
```
├── api_server.py              # Main Flask API server
├── batch_retrain.py           # Batch retraining script
├── requirements.txt           # Python dependencies
├── modules/                   # Core system modules
│   ├── knowledge_base.py      # Knowledge management
│   ├── database_manager.py    # Database operations
│   ├── interaction_logger.py  # Data logging
│   ├── performance_analyzer.py # Analytics
│   └── retrainer.py          # Model retraining
├── database/                  # SQLite databases
├── logs/                      # System logs
├── models/                    # AI model storage
├── frontend/                  # Web interface
└── data_input_processed/      # Processed curriculum data
```

### Adding New Features
1. Create new module in `modules/` directory
2. Add API endpoints in `api_server.py`
3. Update database schema if needed
4. Add logging and error handling
5. Update documentation

### Testing
```bash
# Run API tests
python -m pytest tests/

# Test retraining
python batch_retrain.py --test

# Validate data integrity
python -c "from modules.database_manager import DatabaseManager; db = DatabaseManager(); db.validate_data()"
```

## Educational Impact

### Learning Outcomes
- **Personalized Learning**: Adaptive content based on student needs
- **Misconception Correction**: Targeted remediation of common errors
- **Performance Improvement**: Data-driven learning path optimization
- **Engagement Enhancement**: Dynamic difficulty and recommendations

### Research Applications
- **Educational Analytics**: Large-scale learning pattern analysis
- **AI in Education**: Framework for AI-powered learning systems
- **Curriculum Optimization**: Data-driven curriculum improvement
- **Student Modeling**: Advanced student knowledge modeling

## License

This project is developed for educational purposes. Please ensure compliance with local data protection regulations when deploying.

## Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit pull request

## Support

For technical issues or questions:
- Check the logs in `logs/` directory
- Review API documentation in this README
- Examine database schema in `modules/database_manager.py`

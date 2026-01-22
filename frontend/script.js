const API_BASE = 'http://localhost:5001';
let currentSession = null;
let currentQuiz = null;
let isWaitingForResponse = false;
let conversationHistory = [];
const MAX_HISTORY_LENGTH = 10;

// Utility functions
function showLoading(panelId) {
    const loadingElement = document.getElementById(panelId);
    if (loadingElement) {
        loadingElement.classList.remove('hidden');
    }
    isWaitingForResponse = true;
}

function hideLoading(panelId) {
    const loadingElement = document.getElementById(panelId);
    if (loadingElement) {
        loadingElement.classList.add('hidden');
    }
    isWaitingForResponse = false;
}

function showError(panelId, message) {
    const contentElement = document.getElementById(panelId);
    if (contentElement) {
        contentElement.innerHTML = `
            <div class="error">
                <p>❌ Error</p>
                <p>${message}</p>
            </div>
        `;
    }
}

function addMessage(content, sender = 'user') {
    const chatContainer = document.getElementById('chat-container');
    if (!chatContainer) return;

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    const senderName = sender === 'user' ? 'You' : 'Science Tutor';
    messageDiv.innerHTML = `<strong>${senderName}:</strong> ${content}`;
    chatContainer.appendChild(messageDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;

    // Add to conversation history for context
    addToConversationHistory(content, sender);
}

function addToConversationHistory(content, sender) {
    const historyEntry = {
        content: content,
        sender: sender,
        timestamp: new Date().toISOString()
    };

    conversationHistory.push(historyEntry);

    // Keep only the last MAX_HISTORY_LENGTH messages
    if (conversationHistory.length > MAX_HISTORY_LENGTH) {
        conversationHistory = conversationHistory.slice(-MAX_HISTORY_LENGTH);
    }
}

function getConversationContext() {
    // Return recent conversation history for context
    return conversationHistory.slice(-6); // Last 6 messages for context
}

function formatEducationalResponse(content) {
    // Enhanced educational formatting for chat responses
    let formatted = content;

    // Convert markdown-style formatting to HTML
    formatted = formatted
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        .replace(/^### (.+)$/gm, '<h4>$1</h4>')
        .replace(/^## (.+)$/gm, '<h3>$1</h3>')
        .replace(/^# (.+)$/gm, '<h2>$1</h2>');

    // Add educational icons and formatting
    formatted = formatted
        .replace(/📖 (.+?)(?=\n|$)/g, '📖 <strong>$1</strong>')
        .replace(/🔍 (.+?)(?=\n|$)/g, '🔍 <em>$1</em>')
        .replace(/💡 (.+?)(?=\n|$)/g, '💡 <strong style="color: #4CAF50;">$1</strong>')
        .replace(/⚠️ (.+?)(?=\n|$)/g, '⚠️ <span style="color: #FF9800;">$1</span>')
        .replace(/✅ (.+?)(?=\n|$)/g, '✅ <strong style="color: #4CAF50;">$1</strong>')
        .replace(/❌ (.+?)(?=\n|$)/g, '❌ <span style="color: #F44336;">$1</span>');

    // Format lists
    formatted = formatted
        .replace(/^- (.+)$/gm, '<li>$1</li>')
        .replace(/(<li>.+<\/li>\n?)+/g, '<ul>$&</ul>');

    // Handle line breaks and paragraphs
    formatted = formatted
        .replace(/\n\n/g, '</p><p>')
        .replace(/\n/g, '<br>');

    // Wrap in paragraph tags if not already formatted
    if (!formatted.includes('<p>') && !formatted.includes('<ul>')) {
        formatted = '<p>' + formatted + '</p>';
    }

    // Add educational styling classes
    formatted = formatted.replace(/<p>/g, '<p class="educational-response">');
    formatted = formatted.replace(/<ul>/g, '<ul class="educational-list">');

    return formatted;
}

async function makeAPIRequest(endpoint, data = {}, method = 'POST', retryCount = 0) {
    const maxRetries = 2;
    const retryDelay = 1000; // 1 second

    try {
        const config = {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            timeout: 30000 // 30 second timeout
        };
        if (method === 'POST' && Object.keys(data).length > 0) {
            config.body = JSON.stringify(data);
        }

        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 30000);
        config.signal = controller.signal;

        const response = await fetch(`${API_BASE}${endpoint}`, config);
        clearTimeout(timeoutId);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const result = await response.json();
        return result;

    } catch (error) {
        console.error(`API Error (attempt ${retryCount + 1}):`, error);

        // Retry logic for network errors
        if (retryCount < maxRetries && (
            error.name === 'TypeError' || // Network errors
            error.message.includes('fetch') ||
            error.message.includes('NetworkError') ||
            error.message.includes('Failed to fetch')
        )) {
            console.log(`Retrying request in ${retryDelay}ms...`);
            await new Promise(resolve => setTimeout(resolve, retryDelay));
            return makeAPIRequest(endpoint, data, method, retryCount + 1);
        }

        // Specific error messages based on error type
        let errorMessage = 'Connection error. Please check if the server is running.';

        if (error.message.includes('404')) {
            errorMessage = 'Service not found. Please refresh the page and try again.';
        } else if (error.message.includes('500')) {
            errorMessage = 'Server error occurred. Our team has been notified.';
        } else if (error.message.includes('Timeout') || error.name === 'AbortError') {
            errorMessage = 'Request timed out. Please check your internet connection and try again.';
        } else if (error.message.includes('NetworkError') || error.message.includes('Failed to fetch')) {
            errorMessage = 'Network error. Please check your internet connection and try again.';
        }

        return {
            success: false,
            error: errorMessage,
            errorType: error.name,
            retryCount: retryCount
        };
    }
}

// Grade change handler
async function onGradeChange() {
    const grade = document.getElementById('grade').value;
    const lessonSelect = document.getElementById('lesson');

    if (!grade) {
        lessonSelect.disabled = true;
        lessonSelect.innerHTML = '<option value="">Select Lesson</option>';
        return;
    }

    lessonSelect.disabled = true;
    lessonSelect.innerHTML = '<option value="">Loading lessons...</option>';

    try {
        const result = await makeAPIRequest(`/api/lessons/${encodeURIComponent(grade)}`, {}, 'GET');
        if (result && result.success) {
            lessonSelect.innerHTML = '<option value="">Select Lesson</option>';
            result.lessons.forEach(lesson => {
                const option = document.createElement('option');
                option.value = lesson.file_name;
                option.textContent = lesson.title;
                lessonSelect.appendChild(option);
            });
            lessonSelect.disabled = false;
        } else {
            lessonSelect.innerHTML = '<option value="">Failed to load lessons</option>';
        }
    } catch (error) {
        lessonSelect.innerHTML = '<option value="">Error loading lessons</option>';
    }
}

// Mode switching function
function setMode(mode) {
    currentMode = mode;
    
    // Hide all panels
    document.getElementById('short-notes-panel').classList.add('hidden');
    document.getElementById('quiz-panel').classList.add('hidden');
    document.getElementById('model-paper-panel').classList.add('hidden');
    document.getElementById('chat-panel').classList.add('hidden');
    
    // Show appropriate panel based on mode
    switch(mode) {
        case 'short-notes':
            document.getElementById('short-notes-panel').classList.remove('hidden');
            break;
        case 'quiz':
            document.getElementById('quiz-panel').classList.remove('hidden');
            break;
        case 'model':
            document.getElementById('model-paper-panel').classList.remove('hidden');
            break;
        case 'chat':
            document.getElementById('chat-panel').classList.remove('hidden');
            break;
    }
}

// Short Notes Generation
async function generateShortNotes() {
    const grade = document.getElementById('grade').value;
    const lesson = document.getElementById('lesson').value;
    const contentDiv = document.getElementById('short-notes-content');

    if (!grade || !lesson) {
        showError('short-notes-content', 'Please select both grade and lesson first.');
        return;
    }

    showLoading('short-notes-loading');
    
    try {
        const result = await makeAPIRequest('/api/short-notes/generate', {
            grade: grade,
            lesson: lesson
        });

        if (result && result.success) {
            contentDiv.innerHTML = `
                <div class="quiz-header">
                    <h3>📚 Short Notes: ${result.lesson}</h3>
                    <p>Grade ${result.grade}</p>
                </div>
                <div class="content-display">
                    ${result.content}
                </div>
            `;
        } else {
            showError('short-notes-content', result.error || 'Failed to generate short notes.');
        }
    } catch (error) {
        showError('short-notes-content', 'Error generating short notes. Please try again.');
    } finally {
        hideLoading('short-notes-loading');
    }
}

// Quiz Generation
async function generateQuiz() {
    const grade = document.getElementById('grade').value;
    const lesson = document.getElementById('lesson').value;
    const contentDiv = document.getElementById('quiz-content');

    if (!grade || !lesson) {
        showError('quiz-content', 'Please select both grade and lesson first.');
        return;
    }

    showLoading('quiz-loading');
    
    try {
        const result = await makeAPIRequest('/api/quiz/generate', {
            grade: grade,
            lesson: lesson,
            num_questions: 10
        });

        if (result && result.success) {
            currentQuiz = result.quiz;
            renderQuiz(result.quiz);
        } else {
            showError('quiz-content', result.error || 'Failed to generate quiz.');
        }
    } catch (error) {
        showError('quiz-content', 'Error generating quiz. Please try again.');
    } finally {
        hideLoading('quiz-loading');
    }
}

// Render Quiz
function renderQuiz(quiz) {
    const contentDiv = document.getElementById('quiz-content');
    
    let html = `
        <div class="quiz-header">
            <h3>📝 Quiz: ${quiz.lesson}</h3>
            <p>Grade ${quiz.grade} | ${quiz.questions.length} Questions</p>
        </div>
        <div class="questions">
    `;

    quiz.questions.forEach((question, index) => {
        html += `
            <div class="question" data-question="${index}">
                <div class="question-text">
                    <strong>Question ${index + 1}:</strong> ${question.question}
                </div>
                <div class="options">
        `;
        
        question.options.forEach((option, optionIndex) => {
            const letter = String.fromCharCode(65 + optionIndex); // A, B, C, D
            html += `
                <div class="option">
                    <label>
                        <input type="radio" name="q${index}" value="${letter}">
                        <span class="option-letter">${letter}</span>
                        <span class="option-text">${option}</span>
                    </label>
                </div>
            `;
        });
        
        html += `
                </div>
                <div class="question-actions">
                    <button class="submit-answer" onclick="submitAnswer(${index})">Submit Answer</button>
                </div>
                <div id="feedback-${index}" class="feedback hidden"></div>
            </div>
        `;
    });

    html += `
        </div>
        <div class="quiz-footer">
            <button class="submit-quiz" onclick="submitQuiz()">Submit Quiz</button>
        </div>
    `;

    contentDiv.innerHTML = html;
}

// Submit Answer
async function submitAnswer(questionIndex) {
    const question = currentQuiz.questions[questionIndex];
    const selectedOption = document.querySelector(`input[name="q${questionIndex}"]:checked`);
    const feedbackDiv = document.getElementById(`feedback-${questionIndex}`);

    if (!selectedOption) {
        feedbackDiv.innerHTML = '<div class="feedback incorrect">Please select an answer first!</div>';
        feedbackDiv.classList.remove('hidden');
        return;
    }

    const userAnswer = selectedOption.value;
    const correctAnswer = question.correct_answer;
    
    // Compare answers locally for immediate feedback
    let isCorrect = false;
    
    // Handle both letter (A, B, C, D) and index (0, 1, 2, 3) correct answers
    if (typeof correctAnswer === 'string' && correctAnswer.length === 1 && 'ABCD'.includes(correctAnswer.toUpperCase())) {
        isCorrect = userAnswer.toUpperCase() === correctAnswer.toUpperCase();
    } else if (typeof correctAnswer === 'number') {
        const userIndex = userAnswer.charCodeAt(0) - 65; // Convert A->0, B->1, etc.
        isCorrect = userIndex === correctAnswer;
    } else {
        isCorrect = userAnswer === correctAnswer;
    }
    
    // Convert correct answer to letter for display
    let correctLetter = correctAnswer;
    if (typeof correctAnswer === 'number') {
        correctLetter = String.fromCharCode(65 + correctAnswer);
    }
    
    // Highlight correct and incorrect answers
    const questionDiv = document.querySelector(`[data-question="${questionIndex}"]`);
    const options = questionDiv.querySelectorAll('.option');
    options.forEach((option, index) => {
        const letter = String.fromCharCode(65 + index);
        if (letter === correctLetter.toUpperCase()) {
            option.classList.add('correct-answer');
        }
        const input = option.querySelector('input');
        if (input && input.checked && !isCorrect) {
            option.classList.add('incorrect-answer');
        }
    });

    // Get the correct option text
    let correctOptionIndex = 0;
    if (typeof correctAnswer === 'string' && correctAnswer.length === 1 && 'ABCD'.includes(correctAnswer.toUpperCase())) {
        correctOptionIndex = correctAnswer.toUpperCase().charCodeAt(0) - 65;
    } else if (typeof correctAnswer === 'number') {
        correctOptionIndex = correctAnswer;
    }
    const correctOptionText = question.options[correctOptionIndex] || '';

    // Show feedback with correct answer and explanation
    const feedbackClass = isCorrect ? 'correct' : 'incorrect';
    feedbackDiv.innerHTML = `
        <div class="feedback ${feedbackClass}">
            ${isCorrect ? '✅ Correct! Well done!' : `❌ Incorrect! The correct answer is: <strong>${correctLetter.toUpperCase()}) ${correctOptionText}</strong>`}
            ${question.explanation ? `<br><br><strong>📖 Explanation:</strong><br>${question.explanation}` : ''}
        </div>
    `;
    feedbackDiv.classList.remove('hidden');

    // Update score
    if (isCorrect) {
        if (!currentQuiz.score) currentQuiz.score = 0;
        currentQuiz.score++;
    }

    // Disable further answers for this question
    questionDiv.querySelectorAll('input').forEach(input => input.disabled = true);
    questionDiv.querySelector('.submit-answer').disabled = true;
    
    // Log to server (optional - don't wait for response)
    try {
        makeAPIRequest('/api/quiz/evaluate', {
            question: question.question,
            answer: userAnswer,
            grade: currentQuiz.grade,
            lesson: currentQuiz.lesson,
            student_id: 'anonymous'
        });
    } catch (error) {
        console.log('Failed to log answer to server');
    }
}

// Submit Quiz
function submitQuiz() {
    const totalQuestions = currentQuiz.questions.length;
    const percentage = Math.round((currentQuiz.score / totalQuestions) * 100);
    
    const resultDiv = document.getElementById('quiz-content');
    resultDiv.innerHTML = `
        <div class="quiz-header">
            <h3>🎉 Quiz Completed!</h3>
            <p>Score: ${currentQuiz.score}/${totalQuestions} (${percentage}%)</p>
        </div>
        <div class="content-display">
            <p>${getPerformanceMessage(percentage)}</p>
            <button class="action-button" onclick="generateQuiz()">Take Another Quiz</button>
        </div>
    `;
}

function getPerformanceMessage(percentage) {
    if (percentage >= 90) return "🌟 Excellent work! You've mastered this topic!";
    if (percentage >= 80) return "👏 Great job! You have a good understanding!";
    if (percentage >= 70) return "👍 Good work! Keep practicing to improve further.";
    if (percentage >= 60) return "📚 Not bad! Consider reviewing the material.";
    return "💪 Keep studying! Practice makes perfect.";
}

// Model Paper Generation
let currentModelPaper = null;

async function generateModelPaper() {
    const grade = document.getElementById('grade').value;
    const lesson = document.getElementById('lesson').value;
    const contentDiv = document.getElementById('model-paper-content');

    if (!grade || !lesson) {
        showError('model-paper-content', 'Please select both grade and lesson first.');
        return;
    }

    showLoading('model-paper-loading');
    
    try {
        const result = await makeAPIRequest('/api/model-paper/generate', {
            grade: grade,
            lesson: lesson,
            paper_type: 'standard'
        });

        if (result && result.success) {
            currentModelPaper = result.paper;
            contentDiv.innerHTML = renderModelPaper(result.paper);
        } else {
            showError('model-paper-content', result.error || 'Failed to generate model paper.');
        }
    } catch (error) {
        showError('model-paper-content', 'Error generating model paper. Please try again.');
    } finally {
        hideLoading('model-paper-loading');
    }
}

// Render Model Paper
function renderModelPaper(paper) {
    let html = `
        <div class="model-paper-header">
            <h2>📄 ${paper.title}</h2>
            <p><strong>⏱ Time:</strong> ${paper.time_limit} | <strong>📊 Total Marks:</strong> ${paper.total_marks}</p>
        </div>
    `;

    paper.sections.forEach((section, sectionIndex) => {
        const marksPerQ = section.marks_per_question || 2;
        html += `
            <div class="model-paper-section">
                <h3>Section ${String.fromCharCode(65 + sectionIndex)}: ${section.title}</h3>
                <p class="section-info">Answer all questions. (${marksPerQ} marks each)</p>
        `;

        section.questions.forEach((question, questionIndex) => {
            const qId = `s${sectionIndex}_q${questionIndex}`;
            
            if (section.type === 'mcq' || question.type === 'mcq') {
                html += `
                    <div class="model-paper-question" data-section="${sectionIndex}" data-question="${questionIndex}">
                        <p class="question-number"><strong>${question.number || questionIndex + 1}.</strong> ${question.question}</p>
                        <div class="mcq-options">
                `;
                
                question.options.forEach((option, optionIndex) => {
                    const letter = String.fromCharCode(65 + optionIndex);
                    html += `
                        <div class="mcq-option">
                            <label>
                                <input type="radio" name="${qId}" value="${letter}">
                                <span class="option-letter">${letter}</span>
                                <span class="option-text">${option}</span>
                            </label>
                        </div>
                    `;
                });
                
                html += `
                        </div>
                    </div>
                `;
            } else {
                html += `
                    <div class="model-paper-question" data-section="${sectionIndex}" data-question="${questionIndex}">
                        <p class="question-number"><strong>${question.number || questionIndex + 1}.</strong> ${question.question}</p>
                        <textarea class="short-answer-input" name="${qId}" rows="4" placeholder="Write your answer here..."></textarea>
                    </div>
                `;
            }
        });

        html += `</div>`;
    });

    html += `
        <div class="model-paper-footer">
            <button class="submit-paper-btn" onclick="submitModelPaper()">📝 Submit Paper & Get Marks</button>
        </div>
    `;

    return html;
}

// Submit Model Paper
function submitModelPaper() {
    if (!currentModelPaper) {
        alert('No paper to submit!');
        return;
    }

    let totalMarks = 0;
    let obtainedMarks = 0;
    let results = [];

    currentModelPaper.sections.forEach((section, sectionIndex) => {
        const marksPerQ = section.marks_per_question || 2;
        
        section.questions.forEach((question, questionIndex) => {
            const qId = `s${sectionIndex}_q${questionIndex}`;
            totalMarks += marksPerQ;
            
            if (section.type === 'mcq' || question.type === 'mcq') {
                const selectedOption = document.querySelector(`input[name="${qId}"]:checked`);
                const userAnswer = selectedOption ? selectedOption.value : null;
                const correctAnswer = question.correct_answer;
                const isCorrect = userAnswer && userAnswer.toUpperCase() === correctAnswer.toUpperCase();
                
                if (isCorrect) {
                    obtainedMarks += marksPerQ;
                }
                
                results.push({
                    section: String.fromCharCode(65 + sectionIndex),
                    questionNum: question.number || questionIndex + 1,
                    type: 'mcq',
                    userAnswer: userAnswer || 'Not answered',
                    correctAnswer: correctAnswer,
                    isCorrect: isCorrect,
                    marks: isCorrect ? marksPerQ : 0,
                    maxMarks: marksPerQ,
                    options: question.options
                });
            } else {
                const textarea = document.querySelector(`textarea[name="${qId}"]`);
                const userAnswer = textarea ? textarea.value.trim() : '';
                
                results.push({
                    section: String.fromCharCode(65 + sectionIndex),
                    questionNum: question.number || questionIndex + 1,
                    type: 'short_answer',
                    userAnswer: userAnswer || 'Not answered',
                    sampleAnswer: question.sample_answer || 'Sample answer not available',
                    marks: '(Manual marking required)',
                    maxMarks: marksPerQ
                });
            }
        });
    });

    // Display results
    displayModelPaperResults(results, obtainedMarks, totalMarks);
}

// Display Model Paper Results
function displayModelPaperResults(results, obtainedMarks, totalMarks) {
    const contentDiv = document.getElementById('model-paper-content');
    const percentage = Math.round((obtainedMarks / totalMarks) * 100);
    
    let html = `
        <div class="results-header">
            <h2>📊 Model Paper Results</h2>
            <div class="score-display">
                <p class="score-main"><strong>MCQ Score: ${obtainedMarks}/${totalMarks} marks</strong></p>
                <p class="score-percentage">${percentage}%</p>
                <p class="score-message">${getPerformanceMessage(percentage)}</p>
            </div>
        </div>
        
        <div class="answer-sheet">
            <h3>📋 Answer Sheet with Corrections</h3>
    `;

    results.forEach((result, index) => {
        if (result.type === 'mcq') {
            const statusClass = result.isCorrect ? 'correct' : 'incorrect';
            const statusIcon = result.isCorrect ? '✅' : '❌';
            
            html += `
                <div class="answer-item ${statusClass}">
                    <p class="answer-question"><strong>Q${result.questionNum} (Section ${result.section}):</strong></p>
                    <p>Your Answer: <strong>${result.userAnswer}</strong> ${statusIcon}</p>
                    <p>Correct Answer: <strong class="correct-answer-text">${result.correctAnswer}) ${result.options[result.correctAnswer.charCodeAt(0) - 65]}</strong></p>
                    <p class="marks-info">Marks: ${result.marks}/${result.maxMarks}</p>
                </div>
            `;
        } else {
            html += `
                <div class="answer-item short-answer">
                    <p class="answer-question"><strong>Q${result.questionNum} (Section ${result.section}):</strong></p>
                    <p><strong>Your Answer:</strong></p>
                    <p class="user-answer-text">${result.userAnswer}</p>
                    <p><strong>Sample Answer:</strong></p>
                    <p class="sample-answer-text">${result.sampleAnswer}</p>
                    <p class="marks-info">Marks: ${result.marks}</p>
                </div>
            `;
        }
    });

    html += `
        </div>
        <div class="results-footer">
            <button class="action-button" onclick="generateModelPaper()">📝 Try Another Paper</button>
        </div>
    `;

    contentDiv.innerHTML = html;
}

// Chat Functionality
async function startChat() {
    const grade = document.getElementById('grade').value || 'Grade 10';
    const lesson = document.getElementById('lesson').value || 'General Science';
    
    try {
        const result = await makeAPIRequest('/api/session/start', {
            grade: grade,
            topic: lesson
        });

        if (result && result.success) {
            currentSession = result.session;
            document.getElementById('chat-container').innerHTML = '';
            addMessage(`Hello! I'm your science tutor for ${grade}. Let's learn about ${lesson} together! What would you like to explore?`, 'bot');
        } else {
            addMessage('Failed to start chat session. Please try again.', 'bot');
        }
    } catch (error) {
        addMessage('Error starting chat. Please try again.', 'bot');
    }
}

async function sendMessage() {
    const input = document.getElementById('user-input');
    const message = input.value.trim();

    if (!message || isWaitingForResponse) return;

    addMessage(message, 'user');
    input.value = '';
    showLoading('chat-loading');

    try {
        // Get selected grade and lesson (optional)
        const grade = document.getElementById('grade').value;
        const lesson = document.getElementById('lesson').value;

        const requestData = {
            message: message,
            grade: grade
        };

        // Include lesson if selected (optional for chat)
        if (lesson && lesson !== "") {
            requestData.lesson = lesson;
        }

        // Include session ID if available for conversation continuity
        if (currentSession && currentSession.id) {
            requestData.session_id = currentSession.id;
        }

        const response = await makeAPIRequest('/api/chat', requestData);

        if (response && response.success && response.response) {
            // Format the response content for display
            let content = response.response.content || '';

            // Handle empty responses
            if (!content.trim()) {
                content = "I found some information about your question, but I'm having trouble formatting the response. Please try rephrasing your question.";
            }

            // Enhanced educational formatting
            content = formatEducationalResponse(content);

            addMessage(content, 'bot');

            // Show sources if available
            if (response.response.sources && response.response.sources.length > 0) {
                // Sources are already included in the response
            }
        } else {
            // Enhanced error handling with specific messages
            let errorMessage = 'Sorry, I couldn\'t process that request. Please try again.';

            if (response && response.error) {
                errorMessage = response.error;
            } else if (response && response.errorType === 'AbortError') {
                errorMessage = 'The request timed out. Please check your internet connection and try again.';
            } else if (response && response.errorType === 'TypeError') {
                errorMessage = 'Network error. Please check if the server is running and try again.';
            }

            // Add helpful suggestions for common issues
            if (errorMessage.includes('server') || errorMessage.includes('connection')) {
                errorMessage += ' You can also try refreshing the page.';
            }

            addMessage(`❌ ${errorMessage}`, 'bot');
        }
    } catch (error) {
        console.error('Chat error:', error);
        addMessage('❌ An unexpected error occurred. Please try again or refresh the page.', 'bot');
    } finally {
        hideLoading('chat-loading');
    }
}

// Clear chat
function clearChat() {
    const chatContainer = document.getElementById('chat-container');
    chatContainer.innerHTML = '';
    conversationHistory = []; // Reset conversation history
    addMessage('Chat cleared. How can I help you?', 'bot');
}

// Enter key handler
document.addEventListener('DOMContentLoaded', function() {
    // Add event listener for grade change
    document.getElementById('grade').addEventListener('change', onGradeChange);

    // Add event listener for enter key in chat input
    const userInput = document.getElementById('user-input');
    if (userInput) {
        userInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
    }

    // Set default mode
    setMode('short-notes');
});

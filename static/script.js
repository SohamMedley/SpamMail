const emailContent = document.getElementById('email-content');
const detectBtn = document.getElementById('detect-btn');
const resultsSection = document.getElementById('results-section');
const resultCard = document.getElementById('result-card');
const resultIcon = document.getElementById('result-icon');
const resultTitle = document.getElementById('result-title');
const resultMessage = document.getElementById('result-message');
const spamProgress = document.getElementById('spam-progress');
const legitimateProgress = document.getElementById('legitimate-progress');
const spamPercentage = document.getElementById('spam-percentage');
const legitimatePercentage = document.getElementById('legitimate-percentage');
const confidenceScore = document.getElementById('confidence-score');
const loadingDiv = document.getElementById('loading');
const errorMessage = document.getElementById('error-message');
const analyzeAgainBtn = document.getElementById('analyze-again-btn');

detectBtn.addEventListener('click', analyzeEmail);
analyzeAgainBtn.addEventListener('click', resetForm);
emailContent.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
        analyzeEmail();
    }
});

async function analyzeEmail() {
    const content = emailContent.value.trim();

    if (!content) {
        showError('Please enter email content to analyze');
        return;
    }

    // Show loading state
    loadingDiv.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    errorMessage.classList.add('hidden');
    detectBtn.disabled = true;

    try {
        const response = await fetch('/detect', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email_content: content }),
        });

        if (!response.ok) {
            throw new Error('Failed to analyze email');
        }

        const data = await response.json();
        displayResults(data);
    } catch (error) {
        showError('Error analyzing email. Please try again.');
        console.error('Error:', error);
    } finally {
        loadingDiv.classList.add('hidden');
        detectBtn.disabled = false;
    }
}

function displayResults(data) {
    // Update result card class
    resultCard.classList.remove('spam', 'legitimate');
    resultCard.classList.add(data.is_spam ? 'spam' : 'legitimate');

    // Update icon and title
    resultIcon.textContent = data.is_spam ? '⚠️' : '✓';
    resultTitle.textContent = data.is_spam ? 'SPAM DETECTED' : 'LEGITIMATE EMAIL';

    // Update message
    resultMessage.textContent = data.message;

    // Update progress bars
    spamProgress.style.width = data.spam_probability + '%';
    legitimateProgress.style.width = data.legitimate_probability + '%';

    // Update percentages
    spamPercentage.textContent = data.spam_probability + '%';
    legitimatePercentage.textContent = data.legitimate_probability + '%';

    // Update confidence score
    confidenceScore.textContent = data.confidence + '%';

    // Show results
    resultsSection.classList.remove('hidden');
}

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove('hidden');
}

function resetForm() {
    emailContent.value = '';
    resultsSection.classList.add('hidden');
    errorMessage.classList.add('hidden');
    emailContent.focus();
}
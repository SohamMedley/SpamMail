from flask import Flask, render_template, request, jsonify
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import numpy as np

app = Flask(__name__)

# Initialize the spam detector model
MODEL_PATH = 'spam_model.pkl'
VECTORIZER_PATH = 'vectorizer.pkl'

def train_model():
    """Train the Naive Bayes spam detector model"""
    # Sample training data
    spam_emails = [
        "Click here to win free money now!!!",
        "Congratulations! You've won a prize. Claim it now.",
        "Buy cheap medications online. No prescription needed.",
        "URGENT: Verify your account immediately or it will be closed.",
        "You have inherited $1,000,000 from a distant relative.",
        "Limited time offer! Get 90% off everything today!",
        "Act now! This offer expires in 1 hour.",
        "Enlarge your... naturally and safely.",
        "Work from home and earn $5000 per week!",
        "Nigerian prince needs your help. Wire money now.",
    ]
    
    legitimate_emails = [
        "Hi, how are you doing today?",
        "Meeting scheduled for tomorrow at 2 PM.",
        "Your order has been shipped.",
        "Thank you for your purchase.",
        "Please review the attached document.",
        "Can we schedule a call next week?",
        "Your password reset link is here.",
        "Welcome to our newsletter.",
        "Project update: Everything is on track.",
        "Let's catch up soon!",
    ]
    
    # Combine data
    emails = spam_emails + legitimate_emails
    labels = [1] * len(spam_emails) + [0] * len(legitimate_emails)
    
    # Create and train pipeline
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(lowercase=True, stop_words='english', max_features=1000)),
        ('classifier', MultinomialNB())
    ])
    
    pipeline.fit(emails, labels)
    
    # Save model
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(pipeline, f)
    
    return pipeline

def load_model():
    """Load the trained model"""
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, 'rb') as f:
            return pickle.load(f)
    else:
        return train_model()

# Load model on startup
model = load_model()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/detect', methods=['POST'])
def detect_spam():
    """Detect if email content is spam"""
    data = request.json
    email_content = data.get('email_content', '').strip()
    
    if not email_content:
        return jsonify({'error': 'Please enter email content'}), 400
    
    # Make prediction
    prediction = model.predict([email_content])[0]
    probability = model.predict_proba([email_content])[0]
    
    # Get confidence score
    confidence = max(probability) * 100
    
    result = {
        'is_spam': bool(prediction),
        'confidence': round(confidence, 2),
        'spam_probability': round(probability[1] * 100, 2),
        'legitimate_probability': round(probability[0] * 100, 2),
        'message': 'This email appears to be SPAM ⚠️' if prediction else 'This email appears to be LEGITIMATE ✓'
    }
    
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
import os
import random
import requests
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from models import db, User, LearningHistory, QuestionAttempt
from dotenv import load_dotenv
from sqlalchemy import text
from huggingface_hub import InferenceClient

# Load environment variables
load_dotenv()

app = Flask(__name__)
# Configure Database with Connection Pooling
# ... (Database config remains same)
app.config['SQLALCHEMY_DATABASE_URI'] = "postgresql://neondb_owner:npg_cy40FvqEGrIg@ep-wild-lake-aikx7qm7-pooler.c-4.us-east-1.aws.neon.tech/neondb?sslmode=require"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "pool_pre_ping": True, 
    "pool_recycle": 300,
}
app.secret_key = os.getenv('SECRET_KEY', 'dev_secret_key_fixed_12345')

db.init_app(app)

# API Configuration
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
HUGGINGFACE_API_KEY = os.getenv('HUGGINGFACE_API_KEY')

# Initialize Hugging Face Client
# Using Zephyr 7B Beta for better instruction following than Flan-T5
repo_id = "HuggingFaceH4/zephyr-7b-beta"
client = InferenceClient(token=HUGGINGFACE_API_KEY)

# --- Helper Functions ---
# ... (migrate_schema, get_youtube_videos, get_mock_videos remain same)

def get_huggingface_response(prompt):
    """Query Hugging Face Inference API using InferenceClient."""
    if not HUGGINGFACE_API_KEY:
        return None
    
    formatted_prompt = f"<|system|>\nYou are a helpful educational AI assistant.</s>\n<|user|>\n{prompt}</s>\n<|assistant|>"
    
    try:
        response = client.text_generation(
            formatted_prompt,
            model=repo_id,
            max_new_tokens=250,
            return_full_text=False
        )
        return response.strip()
    except Exception as e:
        print(f"Hugging Face API Error: {e}")
        return None

# --- Helper Functions ---

def migrate_schema():
    """
    Manually check and add 'student_id' column if it doesn't exist.
    This is a quick fix for development environments without Flask-Migrate.
    """
    with app.app_context():
        # Check if column exists
        try:
            with db.engine.connect() as conn:
                # This query works for PostgreSQL
                result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='user' AND column_name='student_id'"))
                if result.rowcount == 0:
                    print("Migrating schema: Adding student_id column...")
                    conn.execute(text("ALTER TABLE \"user\" ADD COLUMN student_id VARCHAR(50) UNIQUE"))
                    conn.commit()
                    print("Schema migration successful.")
                else:
                    print("Schema check: student_id column exists.")
        except Exception as e:
            print(f"Schema migration error (might be ignored if table doesn't exist yet): {e}")

def get_youtube_videos(topic, subject="", course=""):
    """
    Fetch educational videos from YouTube Data API.
    Fallback to Mock data if API Key is missing or quota exceeded.
    """
    search_query = f"{topic} {subject} {course} tutorial lecture educational"
    
    if not YOUTUBE_API_KEY:
        print("YouTube API Key missing. Using Mock Data.")
        return get_mock_videos(topic)

    api_url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        'part': 'snippet',
        'q': search_query,
        'key': YOUTUBE_API_KEY,
        'maxResults': 5,
        'type': 'video',
        'videoEmbeddable': 'true',
        'safeSearch': 'moderate'
    }

    try:
        response = requests.get(api_url, params=params)
        response.raise_for_status()
        data = response.json()

        videos = []
        for item in data.get('items', []):
            video = {
                "id": item['id']['videoId'],
                "title": item['snippet']['title'],
                "channel": item['snippet']['channelTitle'],
                "thumbnail": item['snippet']['thumbnails']['high']['url'],
                "description": item['snippet']['description']
            }
            videos.append(video)
        
        if not videos:
            print("No videos found. Using Mock Data.")
            return get_mock_videos(topic)
            
        return videos

    except Exception as e:
        print(f"YouTube API Error: {e}")
        return get_mock_videos(topic) # Fallback to mock on error

def get_mock_videos(topic):
    """Return high-quality mock video data."""
    return [
        {
            "id": "dQw4w9WgXcQ", # Placeholder to ensure player works
            "title": f"Introduction to {topic}",
            "channel": "Tech Educators",
            "thumbnail": "https://img.youtube.com/vi/dQw4w9WgXcQ/mqdefault.jpg",
            "description": f"A comprehensive guide to learning {topic}."
        },
        {
            "id": "l9nh1l8ZIJQ",
            "title": f"Advanced {topic} Concepts",
            "channel": "Code Master",
            "thumbnail": "https://img.youtube.com/vi/l9nh1l8ZIJQ/mqdefault.jpg",
            "description": f"Deep dive into {topic} with examples."
        },
         {
            "id": "_uQrJ0TkZlc",
            "title": f"{topic} in 10 Minutes",
            "channel": "Quick Learn",
            "thumbnail": "https://img.youtube.com/vi/_uQrJ0TkZlc/mqdefault.jpg",
            "description": f"Fast-paced overview of {topic}."
        }
    ]

def get_huggingface_response(prompt):
    """Query Hugging Face Inference API using InferenceClient (Chat Completion)."""
    if not HUGGINGFACE_API_KEY:
        return None
    
    messages = [
        {"role": "system", "content": "You are a helpful educational AI assistant."},
        {"role": "user", "content": prompt}
    ]
    
    try:
        response = client.chat_completion(
            messages,
            model=repo_id,
            max_tokens=500,
            stream=False
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Hugging Face API Error: {e}")
        return None

def get_questions_logic(topic):
    """Generate questions using HF or Mock."""
    prompt = f"Generate 3 short, important exam-oriented conceptual questions for the topic '{topic}'. Return ONLY the questions as a numbered list."
    
    ai_response = get_huggingface_response(prompt)
    
    if ai_response:
        # Simple parsing of numbered list
        lines = ai_response.split('\n')
        questions = [line.strip() for line in lines if line.strip() and (line[0].isdigit() or line.startswith('-'))]
        # Clean up numbering
        questions = [q.split('.', 1)[1].strip() if '.' in q else q for q in questions]
        return questions[:3] if questions else get_mock_questions_fallback(topic)
    
    return get_mock_questions_fallback(topic)

def get_mock_questions_fallback(topic):
    return [
        f"Explain the core concept of {topic}.",
        f"What are the real-world applications of {topic}?",
        f"Compare {topic} with its alternatives."
    ]

def get_next_topic_logic(topic, course):
    """Generate next topic suggestion."""
    prompt = f"The student has just finished learning '{topic}' in the course '{course}'. Suggest the SINGLE most logical NEXT topic to learn. Return ONLY the topic name."
    
    suggestion = get_huggingface_response(prompt)
    if suggestion:
        # Cleanup
        suggestion = suggestion.replace("Next topic:", "").strip().split('\n')[0]
        return suggestion
    
    return f"Advanced {topic}" # Fallback

def evaluate_answer_logic(topic, question, answer):
    """Evaluate answer using HF or Mock."""
    prompt = f"""
    Evaluate this student answer for the question.
    
    Topic: {topic}
    Question: {question}
    Student Answer: {answer}
    
    Provide output in this EXACT format:
    Score: <0-100 intra-score>
    Feedback: <One sentence critique>
    Ideal Answer: <The correct detailed answer>
    """
    
    ai_response = get_huggingface_response(prompt)
    print(f"AI Raw Response: {ai_response}") # Debugging
    
    score = 0
    feedback = "Could not analyze answer."
    ideal_answer = "Could not generate ideal answer."

    if ai_response:
        import re
        try:
            # Robust Regex Parsing
            score_match = re.search(r'Score:\s*(\d+)', ai_response, re.IGNORECASE)
            feedback_match = re.search(r'Feedback:\s*(.+)', ai_response, re.IGNORECASE)
            ideal_match = re.search(r'Ideal Answer:\s*(.+)', ai_response, re.IGNORECASE | re.DOTALL)
            
            if score_match:
                score = int(score_match.group(1))
            
            if feedback_match:
                feedback = feedback_match.group(1).strip()
                # If Ideal Answer exists, stop feedback there to avoid bleeding
                if "Ideal Answer:" in feedback:
                    feedback = feedback.split("Ideal Answer:")[0].strip()

            if ideal_match:
                ideal_answer = ideal_match.group(1).strip()
            
            # Fallback if parsing failed but we have a blob of text
            if not score_match and not feedback_match:
                 feedback = ai_response[:100] + "..."

            return score, feedback, ideal_answer
        except Exception as e:
             print(f"Parsing Error: {e}")
             return 0, "Error parsing AI response.", "Please try again."
            
    # Mock Fallback
    score = random.randint(60, 95)
    feedback = "Good attempt! You covered the key points." if score > 75 else "Improve precision."
    ideal_answer = f"The ideal answer for {question} involves explaining key principles of {topic}..."
    return score, feedback, ideal_answer
            
    # Mock Fallback
    score = random.randint(60, 95)
    feedback = "Good attempt! You covered the key points." if score > 75 else "Improve precision."
    ideal_answer = f"The ideal answer for {question} involves explaining key principles of {topic}..."
    return score, feedback, ideal_answer

def calculate_streak(user):
    """Update user streak."""
    now = datetime.utcnow()
    if user.last_login:
        delta = now - user.last_login
        if delta.days == 1:
            user.current_streak += 1
        elif delta.days > 1:
            user.current_streak = 1
    else:
        user.current_streak = 1
    user.last_login = now
    db.session.commit()

# --- Routes ---

@app.route('/', methods=['GET', 'POST'])
def home():
    if 'user_id' not in session:
         return redirect(url_for('login'))
    
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username').strip()
        student_id = request.form.get('student_id').strip()

        # Check if student ID exists
        user = User.query.filter_by(student_id=student_id).first()

        if user:
            # Existing ID: Check if name matches
            if user.username.lower() == username.lower():
                # Success: Log in
                session['user_id'] = user.id
                calculate_streak(user)
                return redirect(url_for('home'))
            else:
                # Failure: ID exists but name mismatch
                error = f"Error: Student ID '{student_id}' is already registered to '{user.username}'. Please check your ID."
                return render_template('login.html', error=error)
        else:
            # New ID: Create account
            try:
                new_user = User(username=username, student_id=student_id)
                db.session.add(new_user)
                db.session.commit()
                
                session['user_id'] = new_user.id
                return redirect(url_for('home'))
            except Exception as e:
                db.session.rollback()
                return render_template('login.html', error="An error occurred creating your account. Please try again.")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    topic = request.args.get('topic', 'General')
    course = request.args.get('course', 'General')
    subject = request.args.get('subject', 'General')
    
    # Fetch videos (Mock or Real)
    videos = get_youtube_videos(topic, subject, course)
    
    return render_template('dashboard.html', topic=topic, videos=videos, course=course, subject=subject)

@app.route('/get_questions', methods=['POST'])
def get_questions():
    data = request.json
    topic = data.get('topic')
    questions = get_questions_logic(topic)
    return jsonify(questions)

@app.route('/evaluate_answer', methods=['POST'])
def evaluate_answer():
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    data = request.json
    answer = data.get('answer')
    question = data.get('question')
    topic = data.get('topic')
    
    score, feedback, ideal_answer = evaluate_answer_logic(topic, question, answer)
    
    # Save attempt
    if 'user_id' in session:
        attempt = QuestionAttempt(
            user_id=session['user_id'],
            topic=topic,
            question=question,
            student_answer=answer,
            ai_feedback=feedback,
            score_awarded=score
        )
        db.session.add(attempt)
        
        # Update User Points from gamification
        user = db.session.get(User, session['user_id'])
        if user:
            user.total_points += score
            db.session.commit()
        
    return jsonify({"score": score, "feedback": feedback, "ideal_answer": ideal_answer})

@app.route('/recommend_topic', methods=['POST'])
def recommend_topic():
    data = request.json
    topic = data.get('topic')
    course = data.get('course')
    
    next_topic = get_next_topic_logic(topic, course)
    return jsonify({"next_topic": next_topic})

@app.route('/track_progress', methods=['POST'])
def track_progress():
    data = request.json
    # Save watch history logic here
    if 'user_id' in session:
        history = LearningHistory(
            user_id=session['user_id'],
            course=data.get('course'),
            subject=data.get('subject'),
            topic=data.get('topic'),
            video_id=data.get('videoId'),
            watch_time=data.get('watchTime'),
            completion_percentage=data.get('completion')
        )
        db.session.add(history)
        db.session.commit()
    return jsonify({"status": "success"})

@app.route('/analytics')
def analytics():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = db.session.get(User, session['user_id'])
    history = LearningHistory.query.filter_by(user_id=user.id).order_by(LearningHistory.timestamp.desc()).all()
    
    # Calculate Analytics in Python to avoid Jinja NoneType errors
    total_score = 0
    valid_attempts = 0
    
    for item in history:
        if item.understanding_score is not None:
            total_score += item.understanding_score
            valid_attempts += 1
            
    avg_score = int(total_score / valid_attempts) if valid_attempts > 0 else 0
    
    # Ensure user stats are not None
    if user.total_points is None: user.total_points = 0
    if user.current_streak is None: user.current_streak = 0
    
    return render_template('analytics.html', user=user, history=history, avg_score=avg_score)

if __name__ == '__main__':
    with app.app_context():
        # Attempt to migrate schema (add student_id column if missing)
        migrate_schema()
        db.create_all()
    app.run(debug=True)

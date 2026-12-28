# AI Learning Guide with Understanding Analyzer

[![CI](https://github.com/harshith1432/AI-Learning-Guide-with-Understanding-Analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/harshith1432/AI-Learning-Guide-with-Understanding-Analyzer/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.12-blue.svg)

![Project Banner](https://img.shields.io/badge/AI-Education-blue?style=for-the-badge) ![Python](https://img.shields.io/badge/Python-3.8%2B-green?style=for-the-badge) ![Flask](https://img.shields.io/badge/Flask-3.0-black?style=for-the-badge) ![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

## 📌 Overview
**AI Learning Guide with Understanding Analyzer** is an intelligent educational platform designed to personalize learning through AI-curated content and automated assessment. 

The system leverages:
- **YouTube Data API** to fetch high-quality educational videos tailored to specific topics.
- **Hugging Face Inference API (Zephyr-7b-beta)** to generate conceptual quiz questions and evaluate student answers with detailed feedback.
- **Gamification Elements** (streaks, points) to enhance student engagement.
- **Analytics Dashboard** to track learning progress and understanding over time.

## 🚀 Features
- **Smart Video Curation**: Automatically finds relevant tutorials based on user-selected topics, subjects, and courses.
- **AI-Powered Quizzes**: Generates unique, exam-oriented conceptual questions dynamically.
- **Automated Grading & Feedback**: 
  - Analyzes student answers using LLMs.
  - Provdes a score (0-100).
  - Offers constructive feedback and an "Ideal Answer" for comparison.
- **User Authentication**: Secure login system using Student IDs.
- **Progress Tracking**: Visual analytics dashboard showing quiz performance, learning history, and consistency streaks.
- **Adaptive Recommendations**: Suggests the next logical topic to learn based on current progress.

## 🛠️ Tech Stack
- **Backend**: Python (Flask)
- **Database**: PostgreSQL (SQLAlchemy)
- **AI/ML**: Hugging Face Inference API (Zephyr-7b-beta)
- **External APIs**: YouTube Data API v3
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Styling**: Custom CSS with responsive design

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- PostgreSQL Database
- YouTube Data API Key
- Hugging Face API Key (Read Access)

### 1. Clone the Repository
```bash
git clone https://github.com/harshith1432/AI-Learning-Guide-with-Understanding-Analyzer.git
cd AI-Learning-Guide-with-Understanding-Analyzer
```

### 2. Set Up Virtual Environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory:
```env
SECRET_KEY=your_secret_key
# Database URI (Example for local PostgreSQL)
SQLALCHEMY_DATABASE_URI=postgresql://user:password@localhost/dbname
# API Keys
YOUTUBE_API_KEY=your_youtube_api_key
HUGGINGFACE_API_KEY=your_huggingface_api_key
```

### 5. Initialize Database
The application will automatically create tables on the first run. For manual initialization:
```python
from app import app, db
with app.app_context():
    db.create_all()
```

### 6. Run the Application
```bash
python app.py
```
Visit `http://127.0.0.1:5000` in your browser.

## 📂 Project Structure
```
├── app.py                 # Main Flask application & routes
├── models.py              # Database models (User, LearningHistory, QuestionAttempt)
├── requirements.txt       # Project dependencies
├── .env                   # Environment variables (excluded from git)
├── static/
│   ├── css/              # Stylesheets
│   └── js/               # Frontend logic
└── templates/             # HTML templates (Jinja2)
    ├── index.html
    ├── login.html
    ├── dashboard.html
    └── analytics.html
```

## 🤝 Contributing
Contributions are welcome! Please fork the repository and submit a pull request for any enhancements.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License
Distributed under the MIT License. See `LICENSE` for more information.

## 📞 Contact
Project Maintainer: [Harshith](https://github.com/harshith1432)

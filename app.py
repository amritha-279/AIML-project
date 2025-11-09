from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from ml_model import predict_level
import web_scraper

app = Flask(__name__)
app.secret_key = "learnwise_secret_key"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(app)

# ------------------- DATABASE MODEL -------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    topic = db.Column(db.String(100))
    level = db.Column(db.String(50))
    hours = db.Column(db.Float)

with app.app_context():
    db.create_all()

# ------------------- ROUTES -------------------
@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        user = User(name=name, email=email, password=password)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            flash('Login successful!', 'success')
            return redirect(url_for('study_plan'))
        else:
            flash('Invalid credentials.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/study_plan', methods=['GET', 'POST'])
def study_plan():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    subjects = ["Python", "Data Structures", "Machine Learning", "Java", "C++", "C Programming"]
    predicted_level = None
    videos, books, quizzes = [], [], []
    selected_subject = None
    hours = None
    grade = None
    interest = None

    if request.method == 'POST':
        selected_subject = request.form['subject']
        hours = float(request.form['hours'])
        grade = float(request.form['grade'])
        interest = request.form['interest']

        # 🔹 Updated: Pass all parameters to ML model
        predicted_level = predict_level(selected_subject, hours, grade, interest)

        # 🔹 Fetch resources based on prediction
        videos = web_scraper.fetch_youtube_links(selected_subject, predicted_level)
        books = web_scraper.fetch_books(selected_subject)
        quizzes = web_scraper.fetch_quizzes(selected_subject)

        # 🔹 Save user input to database
        user = User.query.get(session['user_id'])
        user.topic = selected_subject
        user.level = predicted_level
        user.hours = hours
        db.session.commit()

        return render_template(
            'dashboard.html',
            user_name=user.name,
            profile=user,
            resources={'youtube': videos, 'books': books, 'quizzes': quizzes}
        )

    # GET request (render form)
    return render_template(
        'study_plan.html',
        subjects=subjects,
        predicted_level=predicted_level,
        videos=videos,
        books=books,
        quizzes=quizzes,
        selected_subject=selected_subject,
        hours=hours,
        grade=grade,
        interest=interest
    )


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    resources = {
        'youtube': web_scraper.fetch_youtube_links(user.topic, user.level),
        'books': web_scraper.fetch_books(user.topic),
        'quizzes': web_scraper.fetch_quizzes(user.topic)
    }
    return render_template('dashboard.html', user_name=user.name, profile=user, resources=resources)

if __name__ == "__main__":
    app.run(debug=True)

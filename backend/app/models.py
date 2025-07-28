from datetime import datetime
from . import db


# =============================================================================
# User and Role Models
# =============================================================================


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    qualification = db.Column(db.String(120), nullable=True)
    dob = db.Column(db.Date, nullable=True)
    role = db.Column(db.String(20), nullable=False, default='user')  # 'user' or 'admin'

    # Relationship to scores
    scores = db.relationship('Score', back_populates='user', lazy=True)

    def __repr__(self):
        return f'<User {self.username}>'


# =============================================================================
# Content Models
# =============================================================================


class Subject(db.Model):
    __tablename__ = 'subjects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)

    # Relationship to chapters
    # 'chapters' will be a list of Chapter objects associated with this subject
    chapters = db.relationship('Chapter',
                               back_populates='subject',
                               lazy=True,
                               cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Subject {self.name}>'


class Chapter(db.Model):
    __tablename__ = 'chapters'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)

    # Foreign Key to link to the Subject table
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)

    # Relationship to subject
    # 'subject' will be the Subject object this chapter belongs to
    subject = db.relationship('Subject', back_populates='chapters')

    # Relationship to quizzes
    quizzes = db.relationship('Quiz',
                              back_populates='chapter',
                              lazy=True,
                              cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Chapter {self.name}>'


# =============================================================================
# Quiz, Question, and Score Models
# =============================================================================

class Quiz(db.Model):
    __tablename__ = 'quizzes'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    date_of_quiz = db.Column(db.DateTime, nullable=True)
    # Store duration in minutes for easier calculations
    time_duration = db.Column(db.Integer, nullable=False)
    remarks = db.Column(db.Text, nullable=True)

    # Foreign Key to link to the Chapter table
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapters.id'), nullable=False)

    # Relationships
    chapter = db.relationship('Chapter', back_populates='quizzes')
    questions = db.relationship('Question',
                                back_populates='quiz',
                                lazy=True,
                                cascade="all, delete-orphan")
    scores = db.relationship('Score',
                             back_populates='quiz',
                             lazy=True,
                             cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Quiz {self.title}>'


class Question(db.Model):
    __tablename__ = 'questions'

    id = db.Column(db.Integer, primary_key=True)
    question_statement = db.Column(db.Text, nullable=False)
    option1 = db.Column(db.String(200), nullable=False)
    option2 = db.Column(db.String(200), nullable=False)
    option3 = db.Column(db.String(200), nullable=False)
    option4 = db.Column(db.String(200), nullable=False)
    # Store the number (1-4) of the correct option
    correct_option = db.Column(db.Integer, nullable=False)

    # Foreign Key to link to the Quiz table
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)

    # Relationship
    quiz = db.relationship('Quiz', back_populates='questions')

    def __repr__(self):
        return f'<Question {self.id}>'


class Score(db.Model):
    __tablename__ = 'scores'

    id = db.Column(db.Integer, primary_key=True)
    total_scored = db.Column(db.Integer, nullable=False)
    time_stamp_of_attempt = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Foreign Keys
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)

    # Relationships
    user = db.relationship('User', back_populates='scores')
    quiz = db.relationship('Quiz', back_populates='scores')

    def __repr__(self):
        return f'<Score {self.total_scored} by User {self.user_id}>'

from datetime import datetime
from flask import Blueprint, request, jsonify
from sqlalchemy import or_
from ..models import db, Subject, Chapter, Quiz, Question, User
from .auth import admin_required

admin_bp = Blueprint('admin_bp', __name__)


# =============================================================================
# Subject Management
# =============================================================================

@admin_bp.route('/subjects', methods=['POST'])
@admin_required()
def create_subject():
    """Admin: Create a new subject."""
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({"msg": "Subject name is required"}), 400

    if Subject.query.filter_by(name=data['name']).first():
        return jsonify({"msg": "Subject with this name already exists"}), 409

    new_subject = Subject(
        name=data['name'],
        description=data.get('description')
    )
    db.session.add(new_subject)
    db.session.commit()

    return jsonify({"msg": "Subject created successfully", "id": new_subject.id}), 201


@admin_bp.route('/subjects', methods=['GET'])
@admin_required()
def get_all_subjects():
    """Admin: Get a list of all subjects."""
    query = Subject.query
    
    search_term = request.args.get('search')
    if search_term:
        # Use 'ilike' for case-insensitive search
        query = query.filter(Subject.name.ilike(f'%{search_term}%'))
        
    subjects = query.order_by(Subject.name).all()
    
    subject_list = [
        {
            "id": subject.id,
            "name": subject.name,
            "description": subject.description
        } for subject in subjects
    ]
    return jsonify(subject_list), 200


@admin_bp.route('/subjects/<int:subject_id>', methods=['GET'])
@admin_required()
def get_subject(subject_id):
    """Admin: Get a single subject by ID."""
    subject = Subject.query.get_or_404(subject_id)
    return jsonify({
        "id": subject.id,
        "name": subject.name,
        "description": subject.description
    }), 200


@admin_bp.route('/subjects/<int:subject_id>', methods=['PUT'])
@admin_required()
def update_subject(subject_id):
    """Admin: Update an existing subject."""
    subject = Subject.query.get_or_404(subject_id)
    data = request.get_json()

    if not data:
        return jsonify({"msg": "No input data provided"}), 400

    # Uniqueness check
    new_name = data.get('name')
    if new_name and new_name != subject.name and Subject.query.filter_by(name=new_name).first():
        return jsonify({"msg": "Another subject with this name already exists"}), 409

    subject.name = data.get('name', subject.name)
    subject.description = data.get('description', subject.description)

    db.session.commit()
    return jsonify({"msg": "Subject updated successfully"}), 200


@admin_bp.route('/subjects/<int:subject_id>', methods=['DELETE'])
@admin_required()
def delete_subject(subject_id):
    """Admin: Delete a subject."""
    subject = Subject.query.get_or_404(subject_id)
    db.session.delete(subject)
    db.session.commit()
    return jsonify({"msg": "Subject deleted successfully"}), 200


# =============================================================================
# Chapter Management
# =============================================================================

@admin_bp.route('/subjects/<int:subject_id>/chapters', methods=['POST'])
@admin_required()
def create_chapter(subject_id):
    """Admin: Create a new chapter within a subject."""
    # First, ensure the parent subject exists
    Subject.query.get_or_404(subject_id)

    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({"msg": "Chapter name is required"}), 400

    new_chapter = Chapter(
        name=data['name'],
        description=data.get('description'),
        subject_id=subject_id
    )
    db.session.add(new_chapter)
    db.session.commit()

    return jsonify({"msg": "Chapter created successfully", "id": new_chapter.id}), 201


@admin_bp.route('/subjects/<int:subject_id>/chapters', methods=['GET'])
@admin_required()
def get_chapters_for_subject(subject_id):
    """Admin: Get all chapters for a specific subject."""
    subject = Subject.query.get_or_404(subject_id)
    chapters = subject.chapters
    
    chapter_list = [
        {
            "id": chapter.id,
            "name": chapter.name,
            "description": chapter.description,
            "subject_id": chapter.subject_id
        } for chapter in chapters
    ]
    return jsonify(chapter_list), 200


@admin_bp.route('/chapters/<int:chapter_id>', methods=['GET'])
@admin_required()
def get_chapter(chapter_id):
    """Admin: Get a single chapter by its own ID."""
    chapter = Chapter.query.get_or_404(chapter_id)
    return jsonify({
        "id": chapter.id,
        "name": chapter.name,
        "description": chapter.description,
        "subject_id": chapter.subject_id
    }), 200


@admin_bp.route('/chapters/<int:chapter_id>', methods=['PUT'])
@admin_required()
def update_chapter(chapter_id):
    """Admin: Update a chapter's details."""
    chapter = Chapter.query.get_or_404(chapter_id)
    data = request.get_json()

    if not data:
        return jsonify({"msg": "No input data provided"}), 400

    chapter.name = data.get('name', chapter.name)
    chapter.description = data.get('description', chapter.description)
    # The subject_id of a chapter is not typically changed.
    
    db.session.commit()
    return jsonify({"msg": "Chapter updated successfully"}), 200


@admin_bp.route('/chapters/<int:chapter_id>', methods=['DELETE'])
@admin_required()
def delete_chapter(chapter_id):
    """Admin: Delete a chapter."""
    chapter = Chapter.query.get_or_404(chapter_id)
    db.session.delete(chapter)
    db.session.commit()
    return jsonify({"msg": "Chapter deleted successfully"}), 200


# =============================================================================
# Quiz Management
# =============================================================================

@admin_bp.route('/chapters/<int:chapter_id>/quizzes', methods=['POST'])
@admin_required()
def create_quiz(chapter_id):
    """Admin: Create a new quiz within a chapter."""
    Chapter.query.get_or_404(chapter_id)

    data = request.get_json()
    if not data or not data.get('title') or 'time_duration' not in data:
        return jsonify({"msg": "Missing title or time_duration"}), 400

    try:
        duration_minutes = int(data['time_duration'])
        if duration_minutes <= 0:
            return jsonify({"msg": "time_duration must be a positive integer"}), 400
        
        quiz_start_time = None
        if data.get('start_time'):
            quiz_start_time = datetime.strptime(data['start_time'], '%Y-%m-%dT%H:%M')

    except (ValueError, TypeError):
        return jsonify({"msg": "Invalid format for duration or start_time (must be YYYY-MM-DDTHH:MM)"}), 400

    new_quiz = Quiz(
        title=data['title'],
        time_duration=duration_minutes,
        remarks=data.get('remarks'),
        start_time=quiz_start_time,
        chapter_id=chapter_id
    )
    
    db.session.add(new_quiz)
    db.session.commit()

    return jsonify({"msg": "Quiz created successfully", "id": new_quiz.id}), 201


@admin_bp.route('/chapters/<int:chapter_id>/quizzes', methods=['GET'])
@admin_required()
def get_quizzes_for_chapter(chapter_id):
    """Admin: Get all quizzes for a specific chapter."""
    chapter = Chapter.query.get_or_404(chapter_id)
    quizzes = chapter.quizzes

    quiz_list = [
        {
            "id": quiz.id,
            "title": quiz.title,
            "time_duration": quiz.time_duration,
            "remarks": quiz.remarks,
            "chapter_id": quiz.chapter_id,
            "start_time": quiz.start_time.isoformat() if quiz.start_time else None
        } for quiz in quizzes
    ]
    return jsonify(quiz_list), 200


@admin_bp.route('/quizzes/<int:quiz_id>', methods=['GET'])
@admin_required()
def get_quiz(quiz_id):
    """Admin: Get a single quiz by its ID."""
    quiz = Quiz.query.get_or_404(quiz_id)
    return jsonify({
        "id": quiz.id,
        "title": quiz.title,
        "time_duration": quiz.time_duration,
        "remarks": quiz.remarks,
        "chapter_id": quiz.chapter_id,
        "start_time": quiz.start_time.isoformat() if quiz.start_time else None
    }), 200


@admin_bp.route('/quizzes/<int:quiz_id>', methods=['PUT'])
@admin_required()
def update_quiz(quiz_id):
    """Admin: Update a quiz's details."""
    quiz = Quiz.query.get_or_404(quiz_id)
    data = request.get_json()

    if not data:
        return jsonify({"msg": "No input data provided"}), 400

    quiz.title = data.get('title', quiz.title)
    quiz.time_duration = data.get('time_duration', quiz.time_duration)
    quiz.remarks = data.get('remarks', quiz.remarks)

    try:
        if 'time_duration' in data:
            quiz.time_duration = int(data['time_duration'])
        
        if 'start_time' in data and data['start_time']:
            quiz.start_time = datetime.strptime(data['start_time'], '%Y-%m-%dT%H:%M')
            
    except (ValueError, TypeError):
        return jsonify({"msg": "Invalid format for duration or start_time"}), 400

    db.session.commit()
    return jsonify({"msg": "Quiz updated successfully"}), 200


@admin_bp.route('/quizzes/<int:quiz_id>', methods=['DELETE'])
@admin_required()
def delete_quiz(quiz_id):
    """Admin: Delete a quiz."""
    quiz = Quiz.query.get_or_404(quiz_id)
    db.session.delete(quiz)
    db.session.commit()
    return jsonify({"msg": "Quiz deleted successfully"}), 200


# =============================================================================
# Question Management
# =============================================================================

@admin_bp.route('/quizzes/<int:quiz_id>/questions', methods=['POST'])
@admin_required()
def create_question(quiz_id):
    """Admin: Create a new question for a quiz."""
    Quiz.query.get_or_404(quiz_id)

    data = request.get_json()
    required_fields = ['question_statement', 'option1', 'option2', 'option3', 'option4', 'correct_option']
    if not all(field in data for field in required_fields):
        return jsonify({"msg": "Missing required question fields"}), 400

    try:
        correct_option = int(data['correct_option'])
        if not 1 <= correct_option <= 4:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"msg": "correct_option must be an integer between 1 and 4"}), 400

    new_question = Question(
        question_statement=data['question_statement'],
        option1=data['option1'],
        option2=data['option2'],
        option3=data['option3'],
        option4=data['option4'],
        correct_option=correct_option,
        quiz_id=quiz_id
    )
    db.session.add(new_question)
    db.session.commit()

    return jsonify({"msg": "Question created successfully", "id": new_question.id}), 201


@admin_bp.route('/quizzes/<int:quiz_id>/questions', methods=['GET'])
@admin_required()
def get_questions_for_quiz(quiz_id):
    """Admin: Get all questions for a specific quiz."""
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions

    question_list = [
        {
            "id": q.id,
            "question_statement": q.question_statement,
            "option1": q.option1,
            "option2": q.option2,
            "option3": q.option3,
            "option4": q.option4,
            "correct_option": q.correct_option,
            "quiz_id": q.quiz_id
        } for q in questions
    ]
    return jsonify(question_list)


@admin_bp.route('/questions/<int:question_id>', methods=['GET'])
@admin_required()
def get_question(question_id):
    """Admin: Get a single question by its ID."""
    q = Question.query.get_or_404(question_id)
    return jsonify({
        "id": q.id,
        "question_statement": q.question_statement,
        "option1": q.option1,
        "option2": q.option2,
        "option3": q.option3,
        "option4": q.option4,
        "correct_option": q.correct_option,
        "quiz_id": q.quiz_id
    })


@admin_bp.route('/questions/<int:question_id>', methods=['PUT'])
@admin_required()
def update_question(question_id):
    """Admin: Update a question's details."""
    question = Question.query.get_or_404(question_id)
    data = request.get_json()

    if not data:
        return jsonify({"msg": "No input data provided"}), 400

    question.question_statement = data.get('question_statement', question.question_statement)
    question.option1 = data.get('option1', question.option1)
    question.option2 = data.get('option2', question.option2)
    question.option3 = data.get('option3', question.option3)
    question.option4 = data.get('option4', question.option4)
    
    if 'correct_option' in data:
        try:
            correct_option = int(data['correct_option'])
            if not 1 <= correct_option <= 4:
                raise ValueError()
            question.correct_option = correct_option
        except (ValueError, TypeError):
            return jsonify({"msg": "correct_option must be an integer between 1 and 4"}), 400

    db.session.commit()
    return jsonify({"msg": "Question updated successfully"}), 200


@admin_bp.route('/questions/<int:question_id>', methods=['DELETE'])
@admin_required()
def delete_question(question_id):
    """Admin: Delete a question."""
    question = Question.query.get_or_404(question_id)
    db.session.delete(question)
    db.session.commit()
    return jsonify({"msg": "Question deleted successfully"}), 200


# =============================================================================
# User Management
# =============================================================================

@admin_bp.route('/users', methods=['GET'])
@admin_required()
def get_all_users():
    """Admin: Get a list of all registered users."""
    query = User.query
    
    search_term = request.args.get('search')
    if search_term:
        search_pattern = f'%{search_term}%'
        # Search in full_name, username, AND email fields
        query = query.filter(
            or_(
                User.full_name.ilike(search_pattern),
                User.username.ilike(search_pattern),
                User.email.ilike(search_pattern)
            )
        )
        
    # users = query.filter(User.role != 'admin').order_by(User.id).all()
    users = query.order_by(User.id).all()

    user_list = []
    for user in users:
        user_data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "qualification": user.qualification,
            "dob": user.dob.strftime('%Y-%m-%d') if user.dob else None,
            "role": user.role
        }
        user_list.append(user_data)
        
    return jsonify(user_list), 200

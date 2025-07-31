from datetime import datetime, timedelta
from flask import Blueprint, jsonify, make_response, request
from .. import cache
from ..models import db, Subject, Chapter, Quiz, Question, Score, User
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.orm import selectinload

user_bp = Blueprint('user_bp', __name__)

@user_bp.route('/subjects', methods=['GET'])
@jwt_required()
@cache.cached(timeout=600, query_string=True)
def get_all_subjects_with_quizzes():
    """User: Get a list of all subjects, with their chapters and quizzes."""
    query = Subject.query.options(
        selectinload(Subject.chapters).selectinload(Chapter.quizzes)
    )
    
    search_term = request.args.get('search')
    if search_term:
        query = query.filter(Subject.name.ilike(f'%{search_term}%'))
        
    subjects = query.order_by(Subject.name).all()
    
    results = []
    for subject in subjects:
        subject_data = {
            "id": subject.id,
            "name": subject.name,
            "description": subject.description,
            "chapters": []
        }
        for chapter in subject.chapters:
            chapter_data = {
                "id": chapter.id,
                "name": chapter.name,
                "quizzes": []
            }
            for quiz in chapter.quizzes:
                chapter_data["quizzes"].append({
                    "id": quiz.id,
                    "title": quiz.title,
                    "time_duration": quiz.time_duration,
                    "start_time": quiz.start_time.isoformat() if quiz.start_time else None
                })
            subject_data["chapters"].append(chapter_data)
        results.append(subject_data)
        
    return jsonify(results), 200

@user_bp.route('/quizzes/<int:quiz_id>/attempt', methods=['GET'])
@jwt_required()
def get_quiz_for_attempt(quiz_id):
    """
    User: Fetches a quiz for an attempt.
    Does not include the correct_option field for questions.
    """
    quiz = Quiz.query.get_or_404(quiz_id)
    
    def create_no_cache_response(data, status_code):
        response = make_response(jsonify(data), status_code)
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response

    if quiz.start_time:
        now = datetime.utcnow()
        end_time = quiz.start_time + timedelta(minutes=quiz.time_duration)

        if now < quiz.start_time:
            msg = f"This quiz has not started yet. It will be available on {quiz.start_time.strftime('%Y-%m-%d at %H:%M')} UTC."
            return create_no_cache_response({"msg": msg}, 403)
        
        if now > end_time:
            return create_no_cache_response({"msg": "This quiz has already ended."}, 403)

    questions_data = []
    for q in quiz.questions:
        questions_data.append({
            "id": q.id,
            "question_statement": q.question_statement,
            "option1": q.option1,
            "option2": q.option2,
            "option3": q.option3,
            "option4": q.option4,
        })

    quiz_data = {
        "id": quiz.id,
        "title": quiz.title,
        "time_duration": quiz.time_duration,
        "questions": questions_data
    }

    return create_no_cache_response(quiz_data, 200)


@user_bp.route('/quizzes/<int:quiz_id>/submit', methods=['POST'])
@jwt_required()
def submit_quiz_answers(quiz_id):
    """User: Submits answers for a quiz and gets a score."""
    quiz = Quiz.query.get_or_404(quiz_id)
    data = request.get_json()
    answers = data.get('answers') # Expecting a dictionary like {"question_id": "selected_option_num"}

    if not isinstance(answers, dict):
        return jsonify({"msg": "Invalid answers format. Expected a dictionary."}), 400

    score = 0
    correct_answers = {q.id: q.correct_option for q in quiz.questions}

    for question_id, selected_option in answers.items():
        try:
            qid = int(question_id)
            sel_opt = int(selected_option)
            
            if qid in correct_answers and correct_answers[qid] == sel_opt:
                score += 1
        except (ValueError, TypeError):
            continue
            
    # Get the current user's ID from the JWT
    current_user_identity = get_jwt_identity()
    user = User.query.filter_by(username=current_user_identity).first_or_404()

    # Create and save the score record
    new_score_record = Score(
        user_id=user.id,
        quiz_id=quiz.id,
        total_scored=score
    )
    db.session.add(new_score_record)
    db.session.commit()

    return jsonify({
        "msg": "Quiz submitted successfully!",
        "score": score,
        "total_questions": len(quiz.questions)
    }), 200

@user_bp.route('/scores', methods=['GET'])
@jwt_required()
def get_my_scores():
    """User: Fetches all score records for the current user."""
    current_user_identity = get_jwt_identity()
    user = User.query.filter_by(username=current_user_identity).first_or_404()

    scores = Score.query.filter_by(user_id=user.id).options(
        selectinload(Score.quiz).selectinload(Quiz.chapter).selectinload(Chapter.subject)
    ).order_by(Score.time_stamp_of_attempt.desc()).all()

    results = []
    for score in scores:
        total_questions = len(score.quiz.questions)
        results.append({
            "score_id": score.id,
            "quiz_title": score.quiz.title,
            "chapter_name": score.quiz.chapter.name,
            "subject_name": score.quiz.chapter.subject.name,
            "total_scored": score.total_scored,
            "total_questions": total_questions,
            "percentage": round((score.total_scored / total_questions) * 100, 2) if total_questions > 0 else 0,
            "attempted_on": score.time_stamp_of_attempt.isoformat()
        })
        
    return jsonify(results), 200

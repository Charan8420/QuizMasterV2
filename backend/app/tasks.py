import traceback
from app import create_celery_app
from datetime import datetime, timedelta
from calendar import month_name as cal_month_name
from celery.utils.log import get_task_logger
from flask import current_app, render_template
from flask_mail import Message
from .models import User, Quiz, Score
from . import db

celery = create_celery_app()
logger = get_task_logger(__name__)

@celery.task
def send_daily_reminders():
    """
    Sends daily reminders to users who have been inactive
    or for whom new quizzes have been created.
    """
    logger.info("CELERY: Running daily reminder task.")
    mail = current_app.extensions.get('mail')
    
    # Find Inactive Users
    one_day_ago = datetime.utcnow() - timedelta(days=1)
    
    # Get IDs of users who HAVE been active
    active_user_ids = db.session.query(Score.user_id).filter(Score.time_stamp_of_attempt >= one_day_ago).distinct()
    
    # Find users who are NOT in the active list
    inactive_users = User.query.filter(User.role == 'user').filter(~User.id.in_(active_user_ids)).all()

    for user in inactive_users:
        try:
            msg = Message(
                subject="We Miss You at Quiz Master!",
                recipients=[user.email],
                body=f"Hi {user.full_name},\n\nWe noticed you haven't taken a quiz in a while. Come back and test your knowledge!\n\nBest,\nThe Quiz Master Team"
            )
            mail.send(msg)
            logger.info(f"Sent inactivity reminder to {user.email}")
        except Exception as e:
            logger.info(f"Failed to send email to {user.email}: {e}")

    # Find Users with New Quizzes
    new_quizzes = Quiz.query.filter(Quiz.start_time >= one_day_ago).all()
    
    if new_quizzes:
        all_users = User.query.filter(User.role == 'user').all()
        quiz_list_str = "\n".join([f"- {q.title}" for q in new_quizzes])

        for user in all_users:
            if user in inactive_users:
                continue

            try:
                msg = Message(
                    subject="New Quizzes Available on Quiz Master!",
                    recipients=[user.email],
                    body=f"Hi {user.full_name},\n\nCheck out the new quizzes added in the last 24 hours:\n{quiz_list_str}\n\nHappy quizzing!\n\nThe Quiz Master Team"
                )
                mail.send(msg)
                logger.info(f"Sent new quiz notification to {user.email}")
            except Exception as e:
                logger.info(f"Failed to send email to {user.email}: {e}")

    logger.info("CELERY: Daily reminder task finished.")
    return "Daily reminders process completed."

@celery.task
def send_monthly_activity_report(year=None, month=None):
    """
    Generates and sends a monthly activity report to all users.
    If year and month are not provided, it defaults to the previous month.
    """
    logger.info("CELERY: Running monthly activity report task.")
    mail = current_app.extensions.get('mail')
    
    # Calculate Date Range
    if year and month:
        logger.info(f"Generating reports for a specific period: {cal_month_name[month]} {year}")
        try:
            first_day = datetime(year, month, 1)
            if month == 12:
                last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
            else:
                last_day = datetime(year, month + 1, 1) - timedelta(days=1)
        except ValueError:
            logger.error("Invalid year or month provided.")
            return "Invalid year/month."
    else:
        logger.info("Generating reports for the previous month.")
        today = datetime.utcnow()
        last_day = today.replace(day=1) - timedelta(days=1)
        first_day = last_day.replace(day=1)

    start_date = first_day.replace(hour=0, minute=0, second=0, microsecond=0)
    end_date = last_day.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    month_str = cal_month_name[start_date.month]
    logger.info(f"Processing date range: {start_date} to {end_date}")

    # Process Each User
    users = User.query.filter_by(role='user').all()
    for user in users:
        scores = Score.query.filter(
            Score.user_id == user.id,
            Score.time_stamp_of_attempt.between(start_date, end_date)
        ).all()
        
        total_percentage = 0
        scores_with_details = []

        for score in scores:
            total_questions = len(score.quiz.questions)
            percentage = (score.total_scored / total_questions) * 100 if total_questions > 0 else 0
            total_percentage += percentage
            scores_with_details.append({
                'quiz': score.quiz,
                'total_scored': score.total_scored,
                'total_questions': total_questions,
                'percentage': percentage,
            })
            
        # If the user has no scores for the month, set average_score to 0 to avoid division by zero.
        average_score = total_percentage / len(scores) if scores else 0

        # Render and Send Email
        try:
            html_body = render_template(
                'monthly_report.html',
                user=user,
                month_name=month_str,
                scores=scores_with_details,
                average_score=average_score
            )
            msg = Message(
                subject=f"Your Quiz Master Report for {month_str}",
                recipients=[user.email],
                html=html_body
            )
            mail.send(msg)
            logger.info(f"Sent monthly report to {user.email}")
        except Exception as e:
            logger.error(f"Failed to send monthly report to {user.email}: {e}")
            logger.error(traceback.format_exc())
            
    logger.info("CELERY: Monthly report task finished.")
    return "Monthly reports process completed."
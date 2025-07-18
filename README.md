# Quiz Master - V2

Quiz Master is a multi-user web application designed as an exam preparation platform. It features distinct roles for an administrator (Quiz Master) who manages the content and users who take the quizzes.

This project is built using a modern technology stack with a Flask REST API for the backend and a Vue.js single-page application for the frontend.

## Key Features

### Admin (Quiz Master)

- **Content Management:** Full CRUD (Create, Read, Update, Delete) capabilities for:
  - Subjects
  - Chapters within Subjects
  - Quizzes within Chapters
  - Questions (MCQ) within Quizzes
- **User Management:** View all registered users and their details.
- **Quiz Scheduling:** Set a date and time duration for each quiz.
- **Dashboard:** View summary charts and search for users, subjects, or quizzes.
- **Data Export:** Trigger an asynchronous job to export user performance data as a CSV file.

### User

- **Authentication:** Secure user registration and login.
- **Quiz Discovery:** Browse and search for available subjects and quizzes.
- **Quiz Taking:** Attempt quizzes with a real-time timer for each session.
- **Score Tracking:** View scores from all past quiz attempts.
- **Dashboard:** See a summary of personal performance and quiz history.
- **Data Export:** Trigger an asynchronous job to export personal quiz history as a CSV file.

## Built With

- **Backend:** [Flask](https://flask.palletsprojects.com/)
- **Frontend:** [Vue.js 3](https://vuejs.org/)
- **Database:** [SQLite](https://www.sqlite.org/index.html) (via Flask-SQLAlchemy)
- **Styling:** [Bootstrap 5](https://getbootstrap.com/)
- **Authentication:** [Flask-JWT-Extended](https://flask-jwt-extended.readthedocs.io/)
- **Background Jobs:** [Celery](https://docs.celeryq.dev/)
- **Caching & Message Broker:** [Redis](https://redis.io/)

from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

app = create_app()


@app.cli.command("seed")
def seed_db():
    """Seeds the database with an admin user."""
    admin_user = User.query.filter_by(username='admin@quizmaster.com').first()
    if not admin_user:
        admin = User(
            username='admin@quizmaster.com',
            password_hash=generate_password_hash('Admin123'),
            full_name='Admin User',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin user created.")
    else:
        print("Admin user already exists.")


if __name__ == '__main__':
    app.run(debug=True)

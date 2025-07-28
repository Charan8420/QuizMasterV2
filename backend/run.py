from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

app = create_app()


@app.cli.command("init_db")
def init_db_command():
    """Creates new tables, and seeds the admin user."""
    with app.app_context():
        db.create_all()
        print("Created all tables.")

        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin = User(
                username='admin',
                email='admin@quizmaster.com',
                password_hash=generate_password_hash('AdminPassword123'),
                full_name='Admin User',
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created.")
        else:
            print("Admin user already exists.")
    
    print("Database initialized successfully.")


if __name__ == '__main__':
    app.run(debug=True)

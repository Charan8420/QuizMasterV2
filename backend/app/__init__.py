from celery import Celery
from flask import Flask
from flask_caching import Cache
from flask_cors import CORS
from flask_mail import Mail
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
import os
from .config import Config

db = SQLAlchemy()
jwt = JWTManager()
mail = Mail()
cache = Cache()


def create_app(config_class=Config):
    _app_dir = os.path.abspath(os.path.dirname(__file__))
    
    app = Flask(__name__, instance_relative_config=True, template_folder=os.path.join(_app_dir, 'templates'))
    app.config.from_object(config_class)
    app.config.update(
        broker_url='redis://localhost:6379/0',
        result_backend='redis://localhost:6379/1',
        timezone='Asia/Kolkata'
    )

    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    CORS(app)

    db.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    cache.init_app(app)

    # Register Blueprints for API routes
    from .routes.auth import auth_bp
    from .routes.admin import admin_bp
    from .routes.user import user_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(user_bp, url_prefix='/api')

    from . import models

    return app

def create_celery_app(app=None):
    """
    Create a new Celery object and tie it to the Flask
    application's context.
    """
    app = app or create_app()

    celery = Celery(
        app.import_name,
        broker=app.config['broker_url'],
        backend=app.config['result_backend'],
        include=['app.tasks']
    )
    celery.conf.update(app.config)

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery

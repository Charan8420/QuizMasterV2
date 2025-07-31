from datetime import datetime
from flask import request, jsonify, Blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt
from functools import wraps
from sqlalchemy import or_
from ..models import User
from .. import db

auth_bp = Blueprint('auth_bp', __name__)


def admin_required():
    """
    Custom decorator to protect routes that require admin privileges.
    """
    def wrapper(fn):
        @wraps(fn)
        @jwt_required()
        def decorator(*args, **kwargs):
            claims = get_jwt()
            if claims.get("role") == "admin":
                return fn(*args, **kwargs)
            else:
                return jsonify(msg="Admins only!"), 403
        return decorator
    return wrapper


# =============================================================================
# AUTHENTICATION ROUTES
# =============================================================================

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    User registration route.
    """
    data = request.get_json()

    if not data:
        return jsonify({"msg": "No input data provided"}), 400

    if not all(key in data for key in ['username', 'email', 'password', 'full_name']):
        return jsonify({"msg": "Missing username, email, password, or full_name"}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({"msg": "Username already exists"}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"msg": "Email already exists"}), 409

    dob_date = None
    if data.get('dob'):
        try:
            dob_date = datetime.strptime(data['dob'], '%Y-%m-%d').date()
        except (ValueError, TypeError):
            return jsonify({"msg": "Invalid date format for dob. Please use YYYY-MM-DD."}), 400
    
    hashed_password = generate_password_hash(data['password'])
    new_user = User(
        username=data['username'],
        email=data['email'],
        password_hash=hashed_password,
        full_name=data['full_name'],
        qualification=data.get('qualification'),
        dob=dob_date
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"msg": "User created successfully"}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    User and Admin login route.
    """
    data = request.get_json()

    if not data or not data.get('identifier') or not data.get('password'):
        return jsonify({"msg": "Missing identifier or password"}), 400

    identifier = data['identifier']
    
    user = User.query.filter(
        or_(User.username == identifier, User.email == identifier)
    ).first()

    # Verify user and password
    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({"msg": "Bad username or password"}), 401

    # Create token with user's role included in the claims
    additional_claims = {"role": user.role}
    access_token = create_access_token(
        identity=user.username,
        additional_claims=additional_claims
    )

    return jsonify(access_token=access_token)

from flask import request, jsonify, Blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt
from functools import wraps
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

    # Input validation
    if not data or not data.get('username') or not data.get('password') or not data.get('full_name'):
        return jsonify({"msg": "Missing username, password, or full_name"}), 400

    # Check if user already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"msg": "Username already exists"}), 409

    # Create new user
    hashed_password = generate_password_hash(data['password'])
    new_user = User(
        username=data['username'],
        password_hash=hashed_password,
        full_name=data['full_name'],
        qualification=data.get('qualification'),
        dob=data.get('dob')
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

    # Input validation
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"msg": "Missing username or password"}), 400

    user = User.query.filter_by(username=data['username']).first()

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


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    """A protected route to test authentication."""
    claims = get_jwt()
    return jsonify(
        message="Welcome!",
        user_claims=claims
    )

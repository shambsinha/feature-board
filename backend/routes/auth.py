import logging
from flask import Blueprint, request, jsonify, session, current_app
from pydantic import BaseModel, ValidationError, Field
from models import User

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)

class RegisterSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=6, max_length=100)

class LoginSchema(BaseModel):
    email: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
            email:
              type: string
            password:
              type: string
    responses:
      201:
        description: User registered successfully
      400:
        description: Invalid input or user already exists
    """
    try:
        data = request.get_json()
        validated_data = RegisterSchema(**data)
        
        session_db = current_app.config['SESSION_DB']()
        
        existing_user = session_db.query(User).filter(
            (User.username == validated_data.username) | (User.email == validated_data.email)
        ).first()
        
        if existing_user:
            session_db.close()
            return jsonify({"error": "Username or email already exists"}), 400
        
        user = User(
            username=validated_data.username,
            email=validated_data.email
        )
        user.set_password(validated_data.password)
        
        session_db.add(user)
        session_db.commit()
        
        session['user_id'] = user.id
        session['username'] = user.username
        
        result = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "created_at": user.created_at.isoformat()
        }
        session_db.close()
        
        logger.info(f"User registered: {user.username}")
        return jsonify(result), 201
        
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        return jsonify({"error": "Invalid input", "details": e.errors()}), 400
    except Exception as e:
        logger.error(f"Error registering user: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login user
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            email:
              type: string
            password:
              type: string
    responses:
      200:
        description: Login successful
      401:
        description: Invalid credentials
    """
    try:
        data = request.get_json()
        logger.info(f"Login attempt for email: {data.get('email')}")
        validated_data = LoginSchema(**data)
        
        session_db = current_app.config['SESSION_DB']()
        logger.info("Database session created")
        
        user = session_db.query(User).filter(User.email == validated_data.email).first()
        logger.info(f"User query completed, user found: {user is not None}")
        
        if not user:
            session_db.close()
            logger.warning(f"User not found for email: {validated_data.email}")
            return jsonify({"error": "Invalid email or password"}), 401
        
        if not user.check_password(validated_data.password):
            session_db.close()
            logger.warning(f"Invalid password for email: {validated_data.email}")
            return jsonify({"error": "Invalid email or password"}), 401
        
        session['user_id'] = user.id
        session['username'] = user.username
        logger.info(f"Session set for user: {user.username}")
        
        result = {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
        session_db.close()
        
        logger.info(f"User logged in: {user.username}")
        return jsonify(result), 200
        
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        return jsonify({"error": "Invalid input", "details": e.errors()}), 400
    except Exception as e:
        logger.error(f"Error logging in: {e}", exc_info=True)
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    try:
        session.clear()
        logger.info("User logged out")
        return jsonify({"message": "Logged out successfully"}), 200
    except Exception as e:
        logger.error(f"Error logging out: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({"error": "Not authenticated"}), 401
        
        session_db = current_app.config['SESSION_DB']()
        user = session_db.query(User).filter(User.id == user_id).first()
        session_db.close()
        
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        result = {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting current user: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

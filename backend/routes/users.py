import logging
from flask import Blueprint, request, jsonify, current_app
from pydantic import BaseModel, ValidationError, EmailStr
from typing import Optional

logger = logging.getLogger(__name__)

user_bp = Blueprint('users', __name__)

class UserCreateSchema(BaseModel):
    username: str
    email: EmailStr

class UserUpdateSchema(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None

@user_bp.route('/', methods=['POST'])
def create_user():
    try:
        data = request.get_json()
        validated_data = UserCreateSchema(**data)
        
        from models import User
        session = current_app.config['SESSION_DB']()
        
        existing_user = session.query(User).filter(
            (User.username == validated_data.username) | (User.email == validated_data.email)
        ).first()
        
        if existing_user:
            session.close()
            return jsonify({"error": "Username or email already exists"}), 400
        
        user = User(username=validated_data.username, email=validated_data.email)
        session.add(user)
        session.commit()
        
        result = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "created_at": user.created_at.isoformat()
        }
        session.close()
        
        logger.info(f"Created user: {user.username}")
        return jsonify(result), 201
        
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        return jsonify({"error": "Invalid input", "details": e.errors()}), 400
    except Exception as e:
        logger.error(f"Error creating user: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

@user_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        from models import User
        session = current_app.config['SESSION_DB']()
        
        user = session.query(User).filter(User.id == user_id).first()
        session.close()
        
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        result = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "created_at": user.created_at.isoformat()
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting user: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

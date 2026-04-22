import logging
from flask import Blueprint, request, jsonify, current_app
from pydantic import BaseModel, ValidationError, Field

logger = logging.getLogger(__name__)

comment_bp = Blueprint('comments', __name__)

class CommentCreateSchema(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)
    user_id: int
    feature_request_id: int

@comment_bp.route('/', methods=['POST'])
def create_comment():
    try:
        data = request.get_json()
        validated_data = CommentCreateSchema(**data)
        
        from models import Comment, User, FeatureRequest
        session = current_app.config['SESSION_DB']()
        
        user = session.query(User).filter(User.id == validated_data.user_id).first()
        if not user:
            session.close()
            return jsonify({"error": "User not found"}), 404
        
        feature_request = session.query(FeatureRequest).filter(
            FeatureRequest.id == validated_data.feature_request_id
        ).first()
        if not feature_request:
            session.close()
            return jsonify({"error": "Feature request not found"}), 404
        
        comment = Comment(
            content=validated_data.content,
            user_id=validated_data.user_id,
            feature_request_id=validated_data.feature_request_id
        )
        session.add(comment)
        session.commit()
        
        result = {
            "id": comment.id,
            "content": comment.content,
            "user_id": comment.user_id,
            "username": user.username,
            "feature_request_id": comment.feature_request_id,
            "created_at": comment.created_at.isoformat()
        }
        session.close()
        
        logger.info(f"Created comment for feature {comment.feature_request_id}")
        return jsonify(result), 201
        
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        return jsonify({"error": "Invalid input", "details": e.errors()}), 400
    except Exception as e:
        logger.error(f"Error creating comment: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

@comment_bp.route('/feature/<int:fr_id>', methods=['GET'])
def get_comments_for_feature(fr_id):
    try:
        from models import Comment
        session = current_app.config['SESSION_DB']()
        
        comments = session.query(Comment).filter(
            Comment.feature_request_id == fr_id
        ).order_by(Comment.created_at.desc()).all()
        session.close()
        
        result = [{
            "id": comment.id,
            "content": comment.content,
            "user_id": comment.user_id,
            "username": comment.user.username,
            "feature_request_id": comment.feature_request_id,
            "created_at": comment.created_at.isoformat()
        } for comment in comments]
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting comments: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

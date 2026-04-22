import logging
from flask import Blueprint, request, jsonify, current_app
from pydantic import BaseModel, ValidationError, Field

logger = logging.getLogger(__name__)

feature_request_bp = Blueprint('feature_requests', __name__)

class FeatureRequestCreateSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1, max_length=1000)
    user_id: int
    status: str = Field(default='open', pattern='^(open|in_progress|completed|rejected)$')

class FeatureRequestUpdateSchema(BaseModel):
    title: str = Field(None, min_length=1, max_length=200)
    description: str = Field(None, min_length=1, max_length=1000)
    status: str = Field(None, pattern='^(open|in_progress|completed|rejected)$')

@feature_request_bp.route('/', methods=['POST'])
def create_feature_request():
    try:
        data = request.get_json()
        validated_data = FeatureRequestCreateSchema(**data)
        
        from models import FeatureRequest, User
        session = current_app.config['SESSION_DB']()
        
        user = session.query(User).filter(User.id == validated_data.user_id).first()
        if not user:
            session.close()
            return jsonify({"error": "User not found"}), 404
        
        feature_request = FeatureRequest(
            title=validated_data.title,
            description=validated_data.description,
            user_id=validated_data.user_id,
            status=validated_data.status
        )
        session.add(feature_request)
        session.commit()
        
        result = {
            "id": feature_request.id,
            "title": feature_request.title,
            "description": feature_request.description,
            "status": feature_request.status,
            "user_id": feature_request.user_id,
            "created_at": feature_request.created_at.isoformat()
        }
        session.close()
        
        logger.info(f"Created feature request: {feature_request.title}")
        return jsonify(result), 201
        
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        return jsonify({"error": "Invalid input", "details": e.errors()}), 400
    except Exception as e:
        logger.error(f"Error creating feature request: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

@feature_request_bp.route('/', methods=['GET'])
def get_feature_requests():
    try:
        from models import FeatureRequest
        from sqlalchemy import or_
        
        session = current_app.config['SESSION_DB']()
        
        query = session.query(FeatureRequest)
        
        # Search by title or description
        search = request.args.get('search', '')
        if search:
            query = query.filter(
                or_(
                    FeatureRequest.title.ilike(f'%{search}%'),
                    FeatureRequest.description.ilike(f'%{search}%')
                )
            )
        
        # Filter by status
        status = request.args.get('status')
        if status:
            query = query.filter(FeatureRequest.status == status)
        
        # Filter by user_id
        user_id = request.args.get('user_id')
        if user_id:
            query = query.filter(FeatureRequest.user_id == int(user_id))
        
        # Sort options
        sort_by = request.args.get('sort_by', 'created_at')
        sort_order = request.args.get('sort_order', 'desc')
        
        if sort_by in ['title', 'status', 'created_at']:
            order_column = getattr(FeatureRequest, sort_by)
            if sort_order == 'asc':
                query = query.order_by(order_column.asc())
            else:
                query = query.order_by(order_column.desc())
        
        feature_requests = query.all()
        session.close()
        
        result = [{
            "id": fr.id,
            "title": fr.title,
            "description": fr.description,
            "status": fr.status,
            "user_id": fr.user_id,
            "created_at": fr.created_at.isoformat()
        } for fr in feature_requests]
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting feature requests: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

@feature_request_bp.route('/<int:fr_id>', methods=['GET'])
def get_feature_request(fr_id):
    try:
        from models import FeatureRequest
        session = current_app.config['SESSION_DB']()
        
        feature_request = session.query(FeatureRequest).filter(FeatureRequest.id == fr_id).first()
        session.close()
        
        if not feature_request:
            return jsonify({"error": "Feature request not found"}), 404
        
        result = {
            "id": feature_request.id,
            "title": feature_request.title,
            "description": feature_request.description,
            "status": feature_request.status,
            "user_id": feature_request.user_id,
            "created_at": feature_request.created_at.isoformat()
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting feature request: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

@feature_request_bp.route('/<int:fr_id>', methods=['PUT'])
def update_feature_request(fr_id):
    try:
        data = request.get_json()
        validated_data = FeatureRequestUpdateSchema(**data)
        
        from models import FeatureRequest
        session = current_app.config['SESSION_DB']()
        
        feature_request = session.query(FeatureRequest).filter(FeatureRequest.id == fr_id).first()
        if not feature_request:
            session.close()
            return jsonify({"error": "Feature request not found"}), 404
        
        if validated_data.title is not None:
            feature_request.title = validated_data.title
        if validated_data.description is not None:
            feature_request.description = validated_data.description
        if validated_data.status is not None:
            feature_request.status = validated_data.status
        
        session.commit()
        
        result = {
            "id": feature_request.id,
            "title": feature_request.title,
            "description": feature_request.description,
            "status": feature_request.status,
            "user_id": feature_request.user_id,
            "created_at": feature_request.created_at.isoformat()
        }
        session.close()
        
        logger.info(f"Updated feature request: {feature_request.id}")
        return jsonify(result), 200
        
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        return jsonify({"error": "Invalid input", "details": e.errors()}), 400
    except Exception as e:
        logger.error(f"Error updating feature request: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

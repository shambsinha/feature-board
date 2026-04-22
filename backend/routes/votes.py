import logging
from flask import Blueprint, request, jsonify, current_app
from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)

vote_bp = Blueprint('votes', __name__)

class VoteCreateSchema(BaseModel):
    user_id: int
    feature_request_id: int

@vote_bp.route('/', methods=['POST'])
def create_vote():
    try:
        data = request.get_json()
        validated_data = VoteCreateSchema(**data)
        
        from models import Vote, User, FeatureRequest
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
        
        existing_vote = session.query(Vote).filter(
            Vote.user_id == validated_data.user_id,
            Vote.feature_request_id == validated_data.feature_request_id
        ).first()
        
        if existing_vote:
            session.close()
            return jsonify({"error": "User has already voted for this feature request"}), 400
        
        vote = Vote(
            user_id=validated_data.user_id,
            feature_request_id=validated_data.feature_request_id
        )
        session.add(vote)
        session.commit()
        
        result = {
            "id": vote.id,
            "user_id": vote.user_id,
            "feature_request_id": vote.feature_request_id,
            "created_at": vote.created_at.isoformat()
        }
        session.close()
        
        logger.info(f"Created vote: user {vote.user_id} for feature {vote.feature_request_id}")
        return jsonify(result), 201
        
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        return jsonify({"error": "Invalid input", "details": e.errors()}), 400
    except Exception as e:
        logger.error(f"Error creating vote: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

@vote_bp.route('/feature/<int:fr_id>', methods=['GET'])
def get_votes_for_feature(fr_id):
    try:
        from models import Vote
        session = current_app.config['SESSION_DB']()
        
        votes = session.query(Vote).filter(Vote.feature_request_id == fr_id).all()
        session.close()
        
        result = [{
            "id": vote.id,
            "user_id": vote.user_id,
            "feature_request_id": vote.feature_request_id,
            "created_at": vote.created_at.isoformat()
        } for vote in votes]
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting votes: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

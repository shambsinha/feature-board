import logging
from flask import Blueprint, jsonify, current_app

logger = logging.getLogger(__name__)

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/dashboard', methods=['GET'])
def get_dashboard_stats():
    try:
        from models import FeatureRequest, Vote, Comment, User
        session = current_app.config['SESSION_DB']()
        
        total_feature_requests = session.query(FeatureRequest).count()
        total_users = session.query(User).count()
        total_votes = session.query(Vote).count()
        total_comments = session.query(Comment).count()
        
        # Status distribution
        status_distribution = {}
        for status in ['open', 'in_progress', 'completed', 'rejected']:
            count = session.query(FeatureRequest).filter(FeatureRequest.status == status).count()
            status_distribution[status] = count
        
        # Top 5 most voted feature requests
        top_voted = session.query(
            FeatureRequest.id,
            FeatureRequest.title,
            FeatureRequest.status
        ).all()
        
        vote_counts = {}
        for fr in top_voted:
            vote_count = session.query(Vote).filter(Vote.feature_request_id == fr.id).count()
            vote_counts[fr.id] = {
                'title': fr.title,
                'status': fr.status,
                'votes': vote_count
            }
        
        sorted_by_votes = sorted(
            vote_counts.items(),
            key=lambda x: x[1]['votes'],
            reverse=True
        )[:5]
        
        # Recent activity (last 10 feature requests)
        recent_requests = session.query(FeatureRequest).order_by(
            FeatureRequest.created_at.desc()
        ).limit(10).all()
        
        session.close()
        
        result = {
            'total_feature_requests': total_feature_requests,
            'total_users': total_users,
            'total_votes': total_votes,
            'total_comments': total_comments,
            'status_distribution': status_distribution,
            'top_voted': [{'id': k, **v} for k, v in sorted_by_votes],
            'recent_requests': [{
                'id': fr.id,
                'title': fr.title,
                'status': fr.status,
                'created_at': fr.created_at.isoformat()
            } for fr in recent_requests]
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500

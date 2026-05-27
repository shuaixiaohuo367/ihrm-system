from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models.models import PerformanceTemplate, PerformanceReview, Employee
from config.app import db
from datetime import datetime

performance_bp = Blueprint('performance', __name__)

@performance_bp.route('/templates', methods=['GET'])
@jwt_required()
def list_templates():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    query = PerformanceTemplate.query.filter_by(status=1)
    pagination = query.paginate(page=page, per_page=page_size)
    
    templates = []
    for template in pagination.items:
        templates.append({
            'id': template.id,
            'name': template.name,
            'description': template.description,
            'category': template.category,
            'max_score': template.max_score,
            'status': template.status,
            'created_at': template.created_at.isoformat() if template.created_at else None
        })
    
    return jsonify({
        'success': True,
        'data': templates,
        'total': pagination.total,
        'page': page,
        'page_size': page_size
    }), 200

@performance_bp.route('/templates/<int:template_id>', methods=['GET'])
@jwt_required()
def get_template(template_id):
    template = PerformanceTemplate.query.get(template_id)
    
    if not template:
        return jsonify({
            'success': False,
            'message': '模板不存在'
        }), 404
    
    return jsonify({
        'success': True,
        'data': {
            'id': template.id,
            'name': template.name,
            'description': template.description,
            'category': template.category,
            'max_score': template.max_score,
            'status': template.status,
            'created_at': template.created_at.isoformat() if template.created_at else None,
            'updated_at': template.updated_at.isoformat() if template.updated_at else None
        }
    }), 200

@performance_bp.route('/templates', methods=['POST'])
@jwt_required()
def create_template():
    data = request.get_json()
    
    name = data.get('name')
    
    if not name:
        return jsonify({
            'success': False,
            'message': '模板名称不能为空'
        }), 400
    
    template = PerformanceTemplate(
        name=name,
        description=data.get('description'),
        category=data.get('category', 'quarterly'),
        max_score=data.get('max_score', 100)
    )
    
    db.session.add(template)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': template.id,
            'name': template.name,
            'description': template.description,
            'category': template.category,
            'max_score': template.max_score,
            'created_at': template.created_at.isoformat() if template.created_at else None
        }
    }), 201

@performance_bp.route('/templates/<int:template_id>', methods=['PUT'])
@jwt_required()
def update_template(template_id):
    template = PerformanceTemplate.query.get(template_id)
    
    if not template:
        return jsonify({
            'success': False,
            'message': '模板不存在'
        }), 404
    
    data = request.get_json()
    
    if 'name' in data:
        template.name = data['name']
    
    if 'description' in data:
        template.description = data['description']
    
    if 'category' in data:
        template.category = data['category']
    
    if 'max_score' in data:
        template.max_score = data['max_score']
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': template.id,
            'name': template.name,
            'description': template.description,
            'category': template.category,
            'max_score': template.max_score
        }
    }), 200

@performance_bp.route('/templates/<int:template_id>', methods=['DELETE'])
@jwt_required()
def delete_template(template_id):
    template = PerformanceTemplate.query.get(template_id)
    
    if not template:
        return jsonify({
            'success': False,
            'message': '模板不存在'
        }), 404
    
    if PerformanceReview.query.filter_by(template_id=template_id).first():
        return jsonify({
            'success': False,
            'message': '该模板下有评分记录，无法删除'
        }), 400
    
    db.session.delete(template)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '删除成功'
    }), 200

@performance_bp.route('/reviews', methods=['GET'])
@jwt_required()
def list_reviews():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    query = PerformanceReview.query
    pagination = query.paginate(page=page, per_page=page_size)
    
    reviews = []
    for review in pagination.items:
        reviews.append({
            'id': review.id,
            'employee_id': review.employee_id,
            'template_id': review.template_id,
            'score': review.score,
            'comments': review.comments,
            'review_date': review.review_date.isoformat() if review.review_date else None,
            'status': review.status,
            'created_at': review.created_at.isoformat() if review.created_at else None
        })
    
    return jsonify({
        'success': True,
        'data': reviews,
        'total': pagination.total,
        'page': page,
        'page_size': page_size
    }), 200

@performance_bp.route('/reviews', methods=['POST'])
@jwt_required()
def submit_review():
    data = request.get_json()
    
    employee_id = data.get('employee_id')
    template_id = data.get('template_id')
    score = data.get('score')
    
    if not employee_id:
        return jsonify({
            'success': False,
            'message': '员工ID不能为空'
        }), 400
    
    if not template_id:
        return jsonify({
            'success': False,
            'message': '模板ID不能为空'
        }), 400
    
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({
            'success': False,
            'message': '员工不存在'
        }), 404
    
    template = PerformanceTemplate.query.get(template_id)
    if not template:
        return jsonify({
            'success': False,
            'message': '模板不存在'
        }), 404
    
    if score is not None:
        if score < 0 or score > template.max_score:
            return jsonify({
                'success': False,
                'message': f'分数必须在0到{template.max_score}之间'
            }), 400
    
    review_date = None
    if data.get('review_date'):
        review_date = datetime.strptime(data['review_date'], '%Y-%m-%d').date()
    
    review = PerformanceReview(
        employee_id=employee_id,
        template_id=template_id,
        score=score,
        comments=data.get('comments'),
        review_date=review_date,
        status='pending'
    )
    
    db.session.add(review)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': review.id,
            'employee_id': review.employee_id,
            'template_id': review.template_id,
            'score': review.score,
            'comments': review.comments,
            'review_date': review.review_date.isoformat() if review.review_date else None,
            'status': review.status,
            'created_at': review.created_at.isoformat() if review.created_at else None
        }
    }), 201

@performance_bp.route('/reviews/<int:review_id>', methods=['GET'])
@jwt_required()
def get_review(review_id):
    review = PerformanceReview.query.get(review_id)
    
    if not review:
        return jsonify({
            'success': False,
            'message': '评分记录不存在'
        }), 404
    
    return jsonify({
        'success': True,
        'data': {
            'id': review.id,
            'employee_id': review.employee_id,
            'template_id': review.template_id,
            'score': review.score,
            'comments': review.comments,
            'review_date': review.review_date.isoformat() if review.review_date else None,
            'status': review.status,
            'created_at': review.created_at.isoformat() if review.created_at else None,
            'updated_at': review.updated_at.isoformat() if review.updated_at else None
        }
    }), 200

@performance_bp.route('/reviews/<int:review_id>', methods=['PUT'])
@jwt_required()
def update_review(review_id):
    review = PerformanceReview.query.get(review_id)
    
    if not review:
        return jsonify({
            'success': False,
            'message': '评分记录不存在'
        }), 404
    
    data = request.get_json()
    
    if 'score' in data:
        template = PerformanceTemplate.query.get(review.template_id)
        if data['score'] < 0 or data['score'] > template.max_score:
            return jsonify({
                'success': False,
                'message': f'分数必须在0到{template.max_score}之间'
            }), 400
        review.score = data['score']
    
    if 'comments' in data:
        review.comments = data['comments']
    
    if 'review_date' in data:
        review.review_date = datetime.strptime(data['review_date'], '%Y-%m-%d').date()
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': review.id,
            'score': review.score,
            'comments': review.comments,
            'review_date': review.review_date.isoformat() if review.review_date else None
        }
    }), 200

@performance_bp.route('/reviews/<int:review_id>', methods=['DELETE'])
@jwt_required()
def delete_review(review_id):
    review = PerformanceReview.query.get(review_id)
    
    if not review:
        return jsonify({
            'success': False,
            'message': '评分记录不存在'
        }), 404
    
    db.session.delete(review)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '删除成功'
    }), 200

@performance_bp.route('/reviews/<int:review_id>/approve', methods=['POST'])
@jwt_required()
def approve_review(review_id):
    review = PerformanceReview.query.get(review_id)
    
    if not review:
        return jsonify({
            'success': False,
            'message': '评分记录不存在'
        }), 404
    
    data = request.get_json()
    approve = data.get('approve')
    comments = data.get('comments', '')
    
    if approve:
        review.status = 'approved'
    else:
        review.status = 'rejected'
    
    review.comments = comments
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': review.id,
            'status': review.status,
            'comments': review.comments
        }
    }), 200

@performance_bp.route('/reviews/<int:review_id>/reject', methods=['POST'])
@jwt_required()
def reject_review(review_id):
    review = PerformanceReview.query.get(review_id)
    
    if not review:
        return jsonify({
            'success': False,
            'message': '评分记录不存在'
        }), 404
    
    data = request.get_json()
    comments = data.get('comments', '')
    
    review.status = 'rejected'
    review.comments = comments
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': review.id,
            'status': review.status,
            'comments': review.comments
        }
    }), 200

@performance_bp.route('/employees/<int:employee_id>/reviews', methods=['GET'])
@jwt_required()
def get_employee_reviews(employee_id):
    employee = Employee.query.get(employee_id)
    
    if not employee:
        return jsonify({
            'success': False,
            'message': '员工不存在'
        }), 404
    
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    query = PerformanceReview.query.filter_by(employee_id=employee_id)
    pagination = query.paginate(page=page, per_page=page_size)
    
    reviews = []
    for review in pagination.items:
        reviews.append({
            'id': review.id,
            'template_id': review.template_id,
            'score': review.score,
            'comments': review.comments,
            'review_date': review.review_date.isoformat() if review.review_date else None,
            'status': review.status
        })
    
    return jsonify({
        'success': True,
        'data': reviews,
        'total': pagination.total
    }), 200

@performance_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_statistics():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = PerformanceReview.query
    
    if start_date:
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        query = query.filter(PerformanceReview.review_date >= start)
    
    if end_date:
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        query = query.filter(PerformanceReview.review_date <= end)
    
    reviews = query.all()
    
    if not reviews:
        return jsonify({
            'success': True,
            'data': {
                'total_count': 0,
                'average_score': 0,
                'approved_count': 0,
                'rejected_count': 0,
                'pending_count': 0
            }
        }), 200
    
    total_count = len(reviews)
    total_score = sum(r.score for r in reviews if r.score is not None)
    average_score = round(total_score / total_count, 2) if total_count > 0 else 0
    approved_count = sum(1 for r in reviews if r.status == 'approved')
    rejected_count = sum(1 for r in reviews if r.status == 'rejected')
    pending_count = sum(1 for r in reviews if r.status == 'pending')
    
    return jsonify({
        'success': True,
        'data': {
            'total_count': total_count,
            'average_score': average_score,
            'approved_count': approved_count,
            'rejected_count': rejected_count,
            'pending_count': pending_count
        }
    }), 200

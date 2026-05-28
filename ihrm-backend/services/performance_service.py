from datetime import datetime
from models.models import PerformanceTemplate, PerformanceReview, Employee
from config.app import db


class PerformanceService:

    @staticmethod
    def list_templates(page=1, page_size=10):
        query = PerformanceTemplate.query.filter_by(status=1)
        pagination = query.paginate(page=page, per_page=page_size)

        templates = []
        for t in pagination.items:
            templates.append({
                'id': t.id,
                'name': t.name,
                'description': t.description,
                'category': t.category,
                'max_score': t.max_score,
                'status': t.status,
                'created_at': t.created_at.isoformat() if t.created_at else None
            })

        return {
            'success': True,
            'data': templates,
            'total': pagination.total,
            'page': page,
            'page_size': page_size
        }, 200

    @staticmethod
    def get_template(template_id):
        template = PerformanceTemplate.query.get(template_id)
        if not template:
            return {'success': False, 'message': '模板不存在'}, 404

        return {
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
        }, 200

    @staticmethod
    def create_template(data):
        name = data.get('name')
        if not name:
            return {'success': False, 'message': '模板名称不能为空'}, 400

        template = PerformanceTemplate(
            name=name,
            description=data.get('description'),
            category=data.get('category', 'quarterly'),
            max_score=data.get('max_score', 100)
        )
        db.session.add(template)
        db.session.commit()

        return {
            'success': True,
            'data': {
                'id': template.id,
                'name': template.name,
                'description': template.description,
                'category': template.category,
                'max_score': template.max_score,
                'created_at': template.created_at.isoformat() if template.created_at else None
            }
        }, 201

    @staticmethod
    def update_template(template_id, data):
        template = PerformanceTemplate.query.get(template_id)
        if not template:
            return {'success': False, 'message': '模板不存在'}, 404

        if 'name' in data:
            template.name = data['name']
        if 'description' in data:
            template.description = data['description']
        if 'category' in data:
            template.category = data['category']
        if 'max_score' in data:
            template.max_score = data['max_score']

        db.session.commit()

        return {
            'success': True,
            'data': {
                'id': template.id,
                'name': template.name,
                'description': template.description,
                'category': template.category,
                'max_score': template.max_score
            }
        }, 200

    @staticmethod
    def delete_template(template_id):
        template = PerformanceTemplate.query.get(template_id)
        if not template:
            return {'success': False, 'message': '模板不存在'}, 404

        if PerformanceReview.query.filter_by(template_id=template_id).first():
            return {'success': False, 'message': '该模板下有评分记录，无法删除'}, 400

        db.session.delete(template)
        db.session.commit()
        return {'success': True, 'message': '删除成功'}, 200

    @staticmethod
    def list_reviews(page=1, page_size=10):
        query = PerformanceReview.query
        pagination = query.paginate(page=page, per_page=page_size)

        reviews = []
        for r in pagination.items:
            reviews.append({
                'id': r.id,
                'employee_id': r.employee_id,
                'template_id': r.template_id,
                'score': r.score,
                'comments': r.comments,
                'review_date': r.review_date.isoformat() if r.review_date else None,
                'status': r.status,
                'created_at': r.created_at.isoformat() if r.created_at else None
            })

        return {
            'success': True,
            'data': reviews,
            'total': pagination.total,
            'page': page,
            'page_size': page_size
        }, 200

    @staticmethod
    def submit_review(data):
        employee_id = data.get('employee_id')
        template_id = data.get('template_id')
        score = data.get('score')

        if not employee_id:
            return {'success': False, 'message': '员工ID不能为空'}, 400
        if not template_id:
            return {'success': False, 'message': '模板ID不能为空'}, 400

        employee = Employee.query.get(employee_id)
        if not employee:
            return {'success': False, 'message': '员工不存在'}, 404

        template = PerformanceTemplate.query.get(template_id)
        if not template:
            return {'success': False, 'message': '模板不存在'}, 404

        if score is not None:
            if score < 0 or score > template.max_score:
                return {'success': False, 'message': f'分数必须在0到{template.max_score}之间'}, 400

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

        return {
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
        }, 201

    @staticmethod
    def get_review(review_id):
        review = PerformanceReview.query.get(review_id)
        if not review:
            return {'success': False, 'message': '评分记录不存在'}, 404

        return {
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
        }, 200

    @staticmethod
    def update_review(review_id, data):
        review = PerformanceReview.query.get(review_id)
        if not review:
            return {'success': False, 'message': '评分记录不存在'}, 404

        if 'score' in data:
            template = PerformanceTemplate.query.get(review.template_id)
            if data['score'] < 0 or data['score'] > template.max_score:
                return {'success': False, 'message': f'分数必须在0到{template.max_score}之间'}, 400
            review.score = data['score']

        if 'comments' in data:
            review.comments = data['comments']

        if 'review_date' in data:
            review.review_date = datetime.strptime(data['review_date'], '%Y-%m-%d').date()

        db.session.commit()

        return {
            'success': True,
            'data': {
                'id': review.id,
                'score': review.score,
                'comments': review.comments,
                'review_date': review.review_date.isoformat() if review.review_date else None
            }
        }, 200

    @staticmethod
    def delete_review(review_id):
        review = PerformanceReview.query.get(review_id)
        if not review:
            return {'success': False, 'message': '评分记录不存在'}, 404

        db.session.delete(review)
        db.session.commit()
        return {'success': True, 'message': '删除成功'}, 200

    @staticmethod
    def approve_review(review_id, data):
        review = PerformanceReview.query.get(review_id)
        if not review:
            return {'success': False, 'message': '评分记录不存在'}, 404

        approve = data.get('approve')
        comments = data.get('comments', '')

        review.status = 'approved' if approve else 'rejected'
        review.comments = comments
        db.session.commit()

        return {
            'success': True,
            'data': {
                'id': review.id,
                'status': review.status,
                'comments': review.comments
            }
        }, 200

    @staticmethod
    def reject_review(review_id, data):
        review = PerformanceReview.query.get(review_id)
        if not review:
            return {'success': False, 'message': '评分记录不存在'}, 404

        comments = data.get('comments', '')
        review.status = 'rejected'
        review.comments = comments
        db.session.commit()

        return {
            'success': True,
            'data': {
                'id': review.id,
                'status': review.status,
                'comments': review.comments
            }
        }, 200

    @staticmethod
    def get_employee_reviews(employee_id, page=1, page_size=10):
        employee = Employee.query.get(employee_id)
        if not employee:
            return {'success': False, 'message': '员工不存在'}, 404

        query = PerformanceReview.query.filter_by(employee_id=employee_id)
        pagination = query.paginate(page=page, per_page=page_size)

        reviews = []
        for r in pagination.items:
            reviews.append({
                'id': r.id,
                'template_id': r.template_id,
                'score': r.score,
                'comments': r.comments,
                'review_date': r.review_date.isoformat() if r.review_date else None,
                'status': r.status
            })

        return {
            'success': True,
            'data': reviews,
            'total': pagination.total
        }, 200

    @staticmethod
    def get_statistics(start_date=None, end_date=None):
        query = PerformanceReview.query

        if start_date:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(PerformanceReview.review_date >= start)
        if end_date:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(PerformanceReview.review_date <= end)

        reviews = query.all()

        if not reviews:
            return {
                'success': True,
                'data': {
                    'total_count': 0,
                    'average_score': 0,
                    'approved_count': 0,
                    'rejected_count': 0,
                    'pending_count': 0
                }
            }, 200

        total_count = len(reviews)
        total_score = sum(r.score for r in reviews if r.score is not None)
        average_score = round(total_score / total_count, 2) if total_count > 0 else 0
        approved_count = sum(1 for r in reviews if r.status == 'approved')
        rejected_count = sum(1 for r in reviews if r.status == 'rejected')
        pending_count = sum(1 for r in reviews if r.status == 'pending')

        return {
            'success': True,
            'data': {
                'total_count': total_count,
                'average_score': average_score,
                'approved_count': approved_count,
                'rejected_count': rejected_count,
                'pending_count': pending_count
            }
        }, 200

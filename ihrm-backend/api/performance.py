from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from services.performance_service import PerformanceService

performance_bp = Blueprint('performance', __name__)


@performance_bp.route('/templates', methods=['GET'])
@jwt_required()
def list_templates():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    result, status = PerformanceService.list_templates(page, page_size)
    return jsonify(result), status


@performance_bp.route('/templates/<int:template_id>', methods=['GET'])
@jwt_required()
def get_template(template_id):
    result, status = PerformanceService.get_template(template_id)
    return jsonify(result), status


@performance_bp.route('/templates', methods=['POST'])
@jwt_required()
def create_template():
    data = request.get_json()
    result, status = PerformanceService.create_template(data)
    return jsonify(result), status


@performance_bp.route('/templates/<int:template_id>', methods=['PUT'])
@jwt_required()
def update_template(template_id):
    data = request.get_json()
    result, status = PerformanceService.update_template(template_id, data)
    return jsonify(result), status


@performance_bp.route('/templates/<int:template_id>', methods=['DELETE'])
@jwt_required()
def delete_template(template_id):
    result, status = PerformanceService.delete_template(template_id)
    return jsonify(result), status


@performance_bp.route('/reviews', methods=['GET'])
@jwt_required()
def list_reviews():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    result, status = PerformanceService.list_reviews(page, page_size)
    return jsonify(result), status


@performance_bp.route('/reviews', methods=['POST'])
@jwt_required()
def submit_review():
    data = request.get_json()
    result, status = PerformanceService.submit_review(data)
    return jsonify(result), status


@performance_bp.route('/reviews/<int:review_id>', methods=['GET'])
@jwt_required()
def get_review(review_id):
    result, status = PerformanceService.get_review(review_id)
    return jsonify(result), status


@performance_bp.route('/reviews/<int:review_id>', methods=['PUT'])
@jwt_required()
def update_review(review_id):
    data = request.get_json()
    result, status = PerformanceService.update_review(review_id, data)
    return jsonify(result), status


@performance_bp.route('/reviews/<int:review_id>', methods=['DELETE'])
@jwt_required()
def delete_review(review_id):
    result, status = PerformanceService.delete_review(review_id)
    return jsonify(result), status


@performance_bp.route('/reviews/<int:review_id>/approve', methods=['POST'])
@jwt_required()
def approve_review(review_id):
    data = request.get_json()
    result, status = PerformanceService.approve_review(review_id, data)
    return jsonify(result), status


@performance_bp.route('/reviews/<int:review_id>/reject', methods=['POST'])
@jwt_required()
def reject_review(review_id):
    data = request.get_json()
    result, status = PerformanceService.reject_review(review_id, data)
    return jsonify(result), status


@performance_bp.route('/employees/<int:employee_id>/reviews', methods=['GET'])
@jwt_required()
def get_employee_reviews(employee_id):
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    result, status = PerformanceService.get_employee_reviews(employee_id, page, page_size)
    return jsonify(result), status


@performance_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_statistics():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    result, status = PerformanceService.get_statistics(start_date, end_date)
    return jsonify(result), status

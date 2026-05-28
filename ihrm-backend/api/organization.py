from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from services.organization_service import OrganizationService, PositionService

organization_bp = Blueprint('organization', __name__)


@organization_bp.route('/departments', methods=['GET'])
@jwt_required()
def list_departments():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    result, status = OrganizationService.list_departments(page, page_size)
    return jsonify(result), status


@organization_bp.route('/departments/tree', methods=['GET'])
@jwt_required()
def get_organization_tree():
    result, status = OrganizationService.get_tree()
    return jsonify(result), status


@organization_bp.route('/departments/<int:department_id>', methods=['GET'])
@jwt_required()
def get_department(department_id):
    result, status = OrganizationService.get_department(department_id)
    return jsonify(result), status


@organization_bp.route('/departments', methods=['POST'])
@jwt_required()
def create_department():
    data = request.get_json()
    result, status = OrganizationService.create_department(data)
    return jsonify(result), status


@organization_bp.route('/departments/<int:department_id>', methods=['PUT'])
@jwt_required()
def update_department(department_id):
    data = request.get_json()
    result, status = OrganizationService.update_department(department_id, data)
    return jsonify(result), status


@organization_bp.route('/departments/<int:department_id>', methods=['DELETE'])
@jwt_required()
def delete_department(department_id):
    result, status = OrganizationService.delete_department(department_id)
    return jsonify(result), status


@organization_bp.route('/departments/<int:department_id>/employees', methods=['GET'])
@jwt_required()
def get_department_employees(department_id):
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    result, status = OrganizationService.get_department_employees(department_id, page, page_size)
    return jsonify(result), status


@organization_bp.route('/positions', methods=['GET'])
@jwt_required()
def list_positions():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    result, status = PositionService.list_positions(page, page_size)
    return jsonify(result), status


@organization_bp.route('/positions', methods=['POST'])
@jwt_required()
def create_position():
    data = request.get_json()
    result, status = PositionService.create_position(data)
    return jsonify(result), status


@organization_bp.route('/positions/<int:position_id>', methods=['GET'])
@jwt_required()
def get_position(position_id):
    result, status = PositionService.get_position(position_id)
    return jsonify(result), status


@organization_bp.route('/positions/<int:position_id>', methods=['PUT'])
@jwt_required()
def update_position(position_id):
    data = request.get_json()
    result, status = PositionService.update_position(position_id, data)
    return jsonify(result), status


@organization_bp.route('/positions/<int:position_id>', methods=['DELETE'])
@jwt_required()
def delete_position(position_id):
    result, status = PositionService.delete_position(position_id)
    return jsonify(result), status

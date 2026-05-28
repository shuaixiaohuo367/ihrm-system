from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from services.employee_service import EmployeeService

employee_bp = Blueprint('employee', __name__)


@employee_bp.route('', methods=['GET'])
@jwt_required()
def list_employees():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    result, status = EmployeeService.list_employees(page, page_size)
    return jsonify(result), status


@employee_bp.route('/search', methods=['GET'])
@jwt_required()
def search_employees():
    keyword = request.args.get('keyword', '')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    result, status = EmployeeService.search_employees(keyword, page, page_size)
    return jsonify(result), status


@employee_bp.route('/<int:employee_id>', methods=['GET'])
@jwt_required()
def get_employee(employee_id):
    result, status = EmployeeService.get_employee(employee_id)
    return jsonify(result), status


@employee_bp.route('', methods=['POST'])
@jwt_required()
def create_employee():
    data = request.get_json()
    result, status = EmployeeService.create_employee(data)
    return jsonify(result), status


@employee_bp.route('/<int:employee_id>', methods=['PUT'])
@jwt_required()
def update_employee(employee_id):
    data = request.get_json()
    result, status = EmployeeService.update_employee(employee_id, data)
    return jsonify(result), status


@employee_bp.route('/<int:employee_id>', methods=['DELETE'])
@jwt_required()
def delete_employee(employee_id):
    result, status = EmployeeService.delete_employee(employee_id)
    return jsonify(result), status


@employee_bp.route('/<int:employee_id>/status', methods=['PATCH'])
@jwt_required()
def change_employee_status(employee_id):
    data = request.get_json()
    status_val = data.get('status')
    result, status = EmployeeService.change_status(employee_id, status_val)
    return jsonify(result), status


@employee_bp.route('/<int:employee_id>/profile', methods=['GET'])
@jwt_required()
def get_employee_profile(employee_id):
    result, status = EmployeeService.get_profile(employee_id)
    return jsonify(result), status


@employee_bp.route('/<int:employee_id>/profile', methods=['PUT'])
@jwt_required()
def update_employee_profile(employee_id):
    data = request.get_json()
    result, status = EmployeeService.update_profile(employee_id, data)
    return jsonify(result), status


@employee_bp.route('/batch', methods=['POST'])
@jwt_required()
def batch_import_employees():
    data = request.get_json()
    employees_data = data.get('employees', [])
    result, status = EmployeeService.batch_import(employees_data)
    return jsonify(result), status

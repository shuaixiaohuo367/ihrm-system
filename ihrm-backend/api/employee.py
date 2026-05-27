from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.models import Employee, Department, Position
from config.app import db
from datetime import datetime
import re

employee_bp = Blueprint('employee', __name__)

@employee_bp.route('', methods=['GET'])
@jwt_required()
def list_employees():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    query = Employee.query.filter_by(status=1)
    
    pagination = query.paginate(page=page, per_page=page_size)
    
    employees = []
    for emp in pagination.items:
        employees.append({
            'id': emp.id,
            'name': emp.name,
            'mobile': emp.mobile,
            'email': emp.email,
            'department_id': emp.department_id,
            'position': emp.position,
            'employment_date': emp.employment_date.isoformat() if emp.employment_date else None,
            'status': emp.status,
            'created_at': emp.created_at.isoformat() if emp.created_at else None
        })
    
    return jsonify({
        'success': True,
        'data': employees,
        'total': pagination.total,
        'page': page,
        'page_size': page_size
    }), 200

@employee_bp.route('/search', methods=['GET'])
@jwt_required()
def search_employees():
    keyword = request.args.get('keyword', '')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    if not keyword:
        return jsonify({
            'success': False,
            'message': '关键词不能为空'
        }), 400
    
    query = Employee.query.filter(
        Employee.status == 1,
        (Employee.name.like(f'%{keyword}%')) | 
        (Employee.mobile.like(f'%{keyword}%')) |
        (Employee.email.like(f'%{keyword}%'))
    )
    
    pagination = query.paginate(page=page, per_page=page_size)
    
    employees = []
    for emp in pagination.items:
        employees.append({
            'id': emp.id,
            'name': emp.name,
            'mobile': emp.mobile,
            'email': emp.email,
            'department_id': emp.department_id,
            'position': emp.position,
            'status': emp.status
        })
    
    return jsonify({
        'success': True,
        'data': employees,
        'total': pagination.total
    }), 200

@employee_bp.route('/<int:employee_id>', methods=['GET'])
@jwt_required()
def get_employee(employee_id):
    employee = Employee.query.get(employee_id)
    
    if not employee:
        return jsonify({
            'success': False,
            'message': '员工不存在'
        }), 404
    
    return jsonify({
        'success': True,
        'data': {
            'id': employee.id,
            'name': employee.name,
            'mobile': employee.mobile,
            'email': employee.email,
            'department_id': employee.department_id,
            'position': employee.position,
            'employment_date': employee.employment_date.isoformat() if employee.employment_date else None,
            'status': employee.status,
            'created_at': employee.created_at.isoformat() if employee.created_at else None,
            'updated_at': employee.updated_at.isoformat() if employee.updated_at else None
        }
    }), 200

def validate_mobile(mobile):
    if mobile and not re.match(r'^1[3-9]\d{9}$', mobile):
        return False
    return True

def validate_email(email):
    if email and not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        return False
    return True

@employee_bp.route('', methods=['POST'])
@jwt_required()
def create_employee():
    data = request.get_json()
    
    name = data.get('name')
    mobile = data.get('mobile')
    email = data.get('email')
    department_id = data.get('department_id')
    position = data.get('position')
    
    if not name:
        return jsonify({
            'success': False,
            'message': '姓名不能为空'
        }), 400
    
    if mobile and not validate_mobile(mobile):
        return jsonify({
            'success': False,
            'message': '手机号格式不正确'
        }), 400
    
    if email and not validate_email(email):
        return jsonify({
            'success': False,
            'message': '邮箱格式不正确'
        }), 400
    
    if department_id:
        department = Department.query.get(department_id)
        if not department:
            return jsonify({
                'success': False,
                'message': '部门不存在'
            }), 404
    
    if Employee.query.filter_by(mobile=mobile).first():
        return jsonify({
            'success': False,
            'message': '手机号已存在'
        }), 400
    
    if email and Employee.query.filter_by(email=email).first():
        return jsonify({
            'success': False,
            'message': '邮箱已存在'
        }), 400
    
    employment_date = None
    if data.get('employment_date'):
        employment_date = datetime.strptime(data['employment_date'], '%Y-%m-%d').date()
    
    employee = Employee(
        name=name,
        mobile=mobile,
        email=email,
        department_id=department_id,
        position=position,
        employment_date=employment_date,
        status=data.get('status', 1)
    )
    
    db.session.add(employee)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': employee.id,
            'name': employee.name,
            'mobile': employee.mobile,
            'email': employee.email,
            'department_id': employee.department_id,
            'position': employee.position,
            'employment_date': employee.employment_date.isoformat() if employee.employment_date else None,
            'status': employee.status,
            'created_at': employee.created_at.isoformat() if employee.created_at else None
        }
    }), 201

@employee_bp.route('/<int:employee_id>', methods=['PUT'])
@jwt_required()
def update_employee(employee_id):
    employee = Employee.query.get(employee_id)
    
    if not employee:
        return jsonify({
            'success': False,
            'message': '员工不存在'
        }), 404
    
    data = request.get_json()
    
    if 'name' in data:
        employee.name = data['name']
    
    if 'mobile' in data:
        existing = Employee.query.filter(
            Employee.mobile == data['mobile'],
            Employee.id != employee_id
        ).first()
        if existing:
            return jsonify({
                'success': False,
                'message': '手机号已存在'
            }), 400
        employee.mobile = data['mobile']
    
    if 'email' in data:
        existing = Employee.query.filter(
            Employee.email == data['email'],
            Employee.id != employee_id
        ).first()
        if existing:
            return jsonify({
                'success': False,
                'message': '邮箱已存在'
            }), 400
        employee.email = data['email']
    
    if 'department_id' in data:
        department = Department.query.get(data['department_id'])
        if not department:
            return jsonify({
                'success': False,
                'message': '部门不存在'
            }), 404
        employee.department_id = data['department_id']
    
    if 'position' in data:
        employee.position = data['position']
    
    if 'employment_date' in data:
        employee.employment_date = datetime.strptime(data['employment_date'], '%Y-%m-%d').date()
    
    if 'status' in data:
        employee.status = data['status']
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': employee.id,
            'name': employee.name,
            'mobile': employee.mobile,
            'email': employee.email,
            'department_id': employee.department_id,
            'position': employee.position,
            'status': employee.status
        }
    }), 200

@employee_bp.route('/<int:employee_id>', methods=['DELETE'])
@jwt_required()
def delete_employee(employee_id):
    employee = Employee.query.get(employee_id)
    
    if not employee:
        return jsonify({
            'success': False,
            'message': '员工不存在'
        }), 404
    
    db.session.delete(employee)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '删除成功'
    }), 200

@employee_bp.route('/<int:employee_id>/status', methods=['PATCH'])
@jwt_required()
def change_employee_status(employee_id):
    employee = Employee.query.get(employee_id)
    
    if not employee:
        return jsonify({
            'success': False,
            'message': '员工不存在'
        }), 404
    
    data = request.get_json()
    status = data.get('status')
    
    if status is None:
        return jsonify({
            'success': False,
            'message': '状态不能为空'
        }), 400
    
    employee.status = status
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': employee.id,
            'status': employee.status
        }
    }), 200

@employee_bp.route('/<int:employee_id>/profile', methods=['GET'])
@jwt_required()
def get_employee_profile(employee_id):
    employee = Employee.query.get(employee_id)
    
    if not employee:
        return jsonify({
            'success': False,
            'message': '员工不存在'
        }), 404
    
    return jsonify({
        'success': True,
        'data': {
            'id': employee.id,
            'name': employee.name,
            'mobile': employee.mobile,
            'email': employee.email,
            'department_id': employee.department_id,
            'position': employee.position,
            'employment_date': employee.employment_date.isoformat() if employee.employment_date else None
        }
    }), 200

@employee_bp.route('/<int:employee_id>/profile', methods=['PUT'])
@jwt_required()
def update_employee_profile(employee_id):
    employee = Employee.query.get(employee_id)
    
    if not employee:
        return jsonify({
            'success': False,
            'message': '员工不存在'
        }), 404
    
    data = request.get_json()
    
    if 'mobile' in data:
        employee.mobile = data['mobile']
    if 'email' in data:
        employee.email = data['email']
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': employee.id,
            'mobile': employee.mobile,
            'email': employee.email
        }
    }), 200

@employee_bp.route('/batch', methods=['POST'])
@jwt_required()
def batch_import_employees():
    data = request.get_json()
    employees_data = data.get('employees', [])
    
    if not employees_data:
        return jsonify({
            'success': False,
            'message': '员工数据不能为空'
        }), 400
    
    created_count = 0
    failed_count = 0
    
    for emp_data in employees_data:
        try:
            if not emp_data.get('name'):
                failed_count += 1
                continue
            
            if Employee.query.filter_by(mobile=emp_data.get('mobile')).first():
                failed_count += 1
                continue
            
            employment_date = None
            if emp_data.get('employment_date'):
                employment_date = datetime.strptime(emp_data['employment_date'], '%Y-%m-%d').date()
            
            employee = Employee(
                name=emp_data['name'],
                mobile=emp_data.get('mobile'),
                email=emp_data.get('email'),
                department_id=emp_data.get('department_id'),
                position=emp_data.get('position'),
                employment_date=employment_date,
                status=emp_data.get('status', 1)
            )
            db.session.add(employee)
            created_count += 1
        except Exception as e:
            failed_count += 1
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'created_count': created_count,
            'failed_count': failed_count
        }
    }), 201

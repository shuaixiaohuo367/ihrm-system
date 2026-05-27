from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models.models import Department, Position, Employee
from config.app import db

organization_bp = Blueprint('organization', __name__)

@organization_bp.route('/departments', methods=['GET'])
@jwt_required()
def list_departments():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    query = Department.query.filter_by(status=1)
    pagination = query.paginate(page=page, per_page=page_size)
    
    departments = []
    for dept in pagination.items:
        departments.append({
            'id': dept.id,
            'name': dept.name,
            'code': dept.code,
            'parent_id': dept.parent_id,
            'description': dept.description,
            'status': dept.status,
            'created_at': dept.created_at.isoformat() if dept.created_at else None
        })
    
    return jsonify({
        'success': True,
        'data': departments,
        'total': pagination.total,
        'page': page,
        'page_size': page_size
    }), 200

@organization_bp.route('/departments/tree', methods=['GET'])
@jwt_required()
def get_organization_tree():
    departments = Department.query.filter_by(status=1).all()
    
    def build_tree(parent_id=None):
        tree = []
        for dept in departments:
            if dept.parent_id == parent_id:
                children = build_tree(dept.id)
                node = {
                    'id': dept.id,
                    'name': dept.name,
                    'code': dept.code,
                    'parent_id': dept.parent_id,
                    'description': dept.description
                }
                if children:
                    node['children'] = children
                tree.append(node)
        return tree
    
    return jsonify({
        'success': True,
        'data': build_tree()
    }), 200

@organization_bp.route('/departments/<int:department_id>', methods=['GET'])
@jwt_required()
def get_department(department_id):
    department = Department.query.get(department_id)
    
    if not department:
        return jsonify({
            'success': False,
            'message': '部门不存在'
        }), 404
    
    return jsonify({
        'success': True,
        'data': {
            'id': department.id,
            'name': department.name,
            'code': department.code,
            'parent_id': department.parent_id,
            'description': department.description,
            'status': department.status,
            'created_at': department.created_at.isoformat() if department.created_at else None,
            'updated_at': department.updated_at.isoformat() if department.updated_at else None
        }
    }), 200

@organization_bp.route('/departments', methods=['POST'])
@jwt_required()
def create_department():
    data = request.get_json()
    
    name = data.get('name')
    code = data.get('code')
    
    if not name:
        return jsonify({
            'success': False,
            'message': '部门名称不能为空'
        }), 400
    
    if not code:
        return jsonify({
            'success': False,
            'message': '部门编码不能为空'
        }), 400
    
    if Department.query.filter_by(code=code).first():
        return jsonify({
            'success': False,
            'message': '部门编码已存在'
        }), 400
    
    parent_id = data.get('parent_id')
    if parent_id:
        parent_dept = Department.query.get(parent_id)
        if not parent_dept:
            return jsonify({
                'success': False,
                'message': '父部门不存在'
            }), 404
    
    department = Department(
        name=name,
        code=code,
        parent_id=parent_id,
        description=data.get('description')
    )
    
    db.session.add(department)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': department.id,
            'name': department.name,
            'code': department.code,
            'parent_id': department.parent_id,
            'description': department.description,
            'created_at': department.created_at.isoformat() if department.created_at else None
        }
    }), 201

@organization_bp.route('/departments/<int:department_id>', methods=['PUT'])
@jwt_required()
def update_department(department_id):
    department = Department.query.get(department_id)
    
    if not department:
        return jsonify({
            'success': False,
            'message': '部门不存在'
        }), 404
    
    data = request.get_json()
    
    if 'name' in data:
        department.name = data['name']
    
    if 'code' in data:
        existing = Department.query.filter(
            Department.code == data['code'],
            Department.id != department_id
        ).first()
        if existing:
            return jsonify({
                'success': False,
                'message': '部门编码已存在'
            }), 400
        department.code = data['code']
    
    if 'parent_id' in data:
        if data['parent_id'] == department.id:
            return jsonify({
                'success': False,
                'message': '不能设置自己为父部门'
            }), 400
        parent_dept = Department.query.get(data['parent_id'])
        if not parent_dept:
            return jsonify({
                'success': False,
                'message': '父部门不存在'
            }), 404
        department.parent_id = data['parent_id']
    
    if 'description' in data:
        department.description = data['description']
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': department.id,
            'name': department.name,
            'code': department.code,
            'parent_id': department.parent_id,
            'description': department.description
        }
    }), 200

@organization_bp.route('/departments/<int:department_id>', methods=['DELETE'])
@jwt_required()
def delete_department(department_id):
    department = Department.query.get(department_id)
    
    if not department:
        return jsonify({
            'success': False,
            'message': '部门不存在'
        }), 404
    
    if Department.query.filter_by(parent_id=department_id).first():
        return jsonify({
            'success': False,
            'message': '该部门下有子部门，无法删除'
        }), 400
    
    if Employee.query.filter_by(department_id=department_id).first():
        return jsonify({
            'success': False,
            'message': '该部门下有员工，无法删除'
        }), 400
    
    db.session.delete(department)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '删除成功'
    }), 200

@organization_bp.route('/departments/<int:department_id>/employees', methods=['GET'])
@jwt_required()
def get_department_employees(department_id):
    department = Department.query.get(department_id)
    
    if not department:
        return jsonify({
            'success': False,
            'message': '部门不存在'
        }), 404
    
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    query = Employee.query.filter_by(department_id=department_id, status=1)
    pagination = query.paginate(page=page, per_page=page_size)
    
    employees = []
    for emp in pagination.items:
        employees.append({
            'id': emp.id,
            'name': emp.name,
            'mobile': emp.mobile,
            'email': emp.email,
            'position': emp.position
        })
    
    return jsonify({
        'success': True,
        'data': employees,
        'total': pagination.total
    }), 200

@organization_bp.route('/positions', methods=['GET'])
@jwt_required()
def list_positions():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    query = Position.query.filter_by(status=1)
    pagination = query.paginate(page=page, per_page=page_size)
    
    positions = []
    for pos in pagination.items:
        positions.append({
            'id': pos.id,
            'name': pos.name,
            'code': pos.code,
            'department_id': pos.department_id,
            'description': pos.description,
            'status': pos.status,
            'created_at': pos.created_at.isoformat() if pos.created_at else None
        })
    
    return jsonify({
        'success': True,
        'data': positions,
        'total': pagination.total,
        'page': page,
        'page_size': page_size
    }), 200

@organization_bp.route('/positions', methods=['POST'])
@jwt_required()
def create_position():
    data = request.get_json()
    
    name = data.get('name')
    code = data.get('code')
    
    if not name:
        return jsonify({
            'success': False,
            'message': '岗位名称不能为空'
        }), 400
    
    if not code:
        return jsonify({
            'success': False,
            'message': '岗位编码不能为空'
        }), 400
    
    if Position.query.filter_by(code=code).first():
        return jsonify({
            'success': False,
            'message': '岗位编码已存在'
        }), 400
    
    department_id = data.get('department_id')
    if department_id:
        department = Department.query.get(department_id)
        if not department:
            return jsonify({
                'success': False,
                'message': '部门不存在'
            }), 404
    
    position = Position(
        name=name,
        code=code,
        department_id=department_id,
        description=data.get('description')
    )
    
    db.session.add(position)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': position.id,
            'name': position.name,
            'code': position.code,
            'department_id': position.department_id,
            'description': position.description,
            'created_at': position.created_at.isoformat() if position.created_at else None
        }
    }), 201

@organization_bp.route('/positions/<int:position_id>', methods=['GET'])
@jwt_required()
def get_position(position_id):
    position = Position.query.get(position_id)
    
    if not position:
        return jsonify({
            'success': False,
            'message': '岗位不存在'
        }), 404
    
    return jsonify({
        'success': True,
        'data': {
            'id': position.id,
            'name': position.name,
            'code': position.code,
            'department_id': position.department_id,
            'description': position.description,
            'status': position.status
        }
    }), 200

@organization_bp.route('/positions/<int:position_id>', methods=['PUT'])
@jwt_required()
def update_position(position_id):
    position = Position.query.get(position_id)
    
    if not position:
        return jsonify({
            'success': False,
            'message': '岗位不存在'
        }), 404
    
    data = request.get_json()
    
    if 'name' in data:
        position.name = data['name']
    
    if 'code' in data:
        existing = Position.query.filter(
            Position.code == data['code'],
            Position.id != position_id
        ).first()
        if existing:
            return jsonify({
                'success': False,
                'message': '岗位编码已存在'
            }), 400
        position.code = data['code']
    
    if 'department_id' in data:
        department = Department.query.get(data['department_id'])
        if not department:
            return jsonify({
                'success': False,
                'message': '部门不存在'
            }), 404
        position.department_id = data['department_id']
    
    if 'description' in data:
        position.description = data['description']
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': {
            'id': position.id,
            'name': position.name,
            'code': position.code,
            'department_id': position.department_id,
            'description': position.description
        }
    }), 200

@organization_bp.route('/positions/<int:position_id>', methods=['DELETE'])
@jwt_required()
def delete_position(position_id):
    position = Position.query.get(position_id)
    
    if not position:
        return jsonify({
            'success': False,
            'message': '岗位不存在'
        }), 404
    
    if Employee.query.filter_by(position_id=position_id).first():
        return jsonify({
            'success': False,
            'message': '该岗位下有员工，无法删除'
        }), 400
    
    db.session.delete(position)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '删除成功'
    }), 200

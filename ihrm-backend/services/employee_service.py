import re
from datetime import datetime
from models.models import Employee, Department
from config.app import db


def validate_mobile(mobile):
    if mobile and not re.match(r'^1[3-9]\d{9}$', mobile):
        return False
    return True


def validate_email(email):
    if email and not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        return False
    return True


class EmployeeService:

    @staticmethod
    def list_employees(page=1, page_size=10):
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

        return {
            'success': True,
            'data': employees,
            'total': pagination.total,
            'page': page,
            'page_size': page_size
        }, 200

    @staticmethod
    def search_employees(keyword, page=1, page_size=10):
        if not keyword:
            return {'success': False, 'message': '关键词不能为空'}, 400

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

        return {'success': True, 'data': employees, 'total': pagination.total}, 200

    @staticmethod
    def get_employee(employee_id):
        employee = Employee.query.get(employee_id)
        if not employee:
            return {'success': False, 'message': '员工不存在'}, 404

        return {
            'success': True,
            'data': EmployeeService._format_employee(employee)
        }, 200

    @staticmethod
    def create_employee(data):
        name = data.get('name')
        mobile = data.get('mobile')
        email = data.get('email')
        department_id = data.get('department_id')

        if not name:
            return {'success': False, 'message': '姓名不能为空'}, 400

        if mobile and not validate_mobile(mobile):
            return {'success': False, 'message': '手机号格式不正确'}, 400

        if email and not validate_email(email):
            return {'success': False, 'message': '邮箱格式不正确'}, 400

        mobile = mobile or None
        email = email or None

        if department_id:
            department = Department.query.get(department_id)
            if not department:
                return {'success': False, 'message': '部门不存在'}, 404

        if mobile and Employee.query.filter_by(mobile=mobile).first():
            return {'success': False, 'message': '手机号已存在'}, 400

        if email and Employee.query.filter_by(email=email).first():
            return {'success': False, 'message': '邮箱已存在'}, 400

        employment_date = None
        if data.get('employment_date'):
            employment_date = datetime.strptime(data['employment_date'], '%Y-%m-%d').date()

        employee = Employee(
            name=name,
            mobile=mobile,
            email=email,
            department_id=department_id,
            position=data.get('position') or None,
            employment_date=employment_date,
            status=data.get('status', 1)
        )

        db.session.add(employee)
        db.session.commit()

        return {
            'success': True,
            'data': EmployeeService._format_employee(employee)
        }, 201

    @staticmethod
    def update_employee(employee_id, data):
        employee = Employee.query.get(employee_id)
        if not employee:
            return {'success': False, 'message': '员工不存在'}, 404

        if 'name' in data:
            employee.name = data['name']

        if 'mobile' in data:
            mobile = data['mobile'] or None
            if mobile:
                existing = Employee.query.filter(
                    Employee.mobile == mobile,
                    Employee.id != employee_id
                ).first()
                if existing:
                    return {'success': False, 'message': '手机号已存在'}, 400
            employee.mobile = mobile

        if 'email' in data:
            email = data['email'] or None
            if email:
                existing = Employee.query.filter(
                    Employee.email == email,
                    Employee.id != employee_id
                ).first()
                if existing:
                    return {'success': False, 'message': '邮箱已存在'}, 400
            employee.email = email

        if 'department_id' in data:
            dept_id = data['department_id'] or None
            if dept_id:
                department = Department.query.get(dept_id)
                if not department:
                    return {'success': False, 'message': '部门不存在'}, 404
            employee.department_id = dept_id

        if 'position' in data:
            employee.position = data['position'] or None

        if 'employment_date' in data:
            employee.employment_date = datetime.strptime(data['employment_date'], '%Y-%m-%d').date()

        if 'status' in data:
            employee.status = data['status']

        db.session.commit()

        return {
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
        }, 200

    @staticmethod
    def delete_employee(employee_id):
        employee = Employee.query.get(employee_id)
        if not employee:
            return {'success': False, 'message': '员工不存在'}, 404

        db.session.delete(employee)
        db.session.commit()
        return {'success': True, 'message': '删除成功'}, 200

    @staticmethod
    def change_status(employee_id, status):
        employee = Employee.query.get(employee_id)
        if not employee:
            return {'success': False, 'message': '员工不存在'}, 404

        employee.status = status
        db.session.commit()
        return {'success': True, 'data': {'id': employee.id, 'status': employee.status}}, 200

    @staticmethod
    def get_profile(employee_id):
        employee = Employee.query.get(employee_id)
        if not employee:
            return {'success': False, 'message': '员工不存在'}, 404

        return {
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
        }, 200

    @staticmethod
    def update_profile(employee_id, data):
        employee = Employee.query.get(employee_id)
        if not employee:
            return {'success': False, 'message': '员工不存在'}, 404

        if 'mobile' in data:
            employee.mobile = data['mobile']
        if 'email' in data:
            employee.email = data['email']

        db.session.commit()
        return {
            'success': True,
            'data': {'id': employee.id, 'mobile': employee.mobile, 'email': employee.email}
        }, 200

    @staticmethod
    def batch_import(employees_data):
        if not employees_data:
            return {'success': False, 'message': '员工数据不能为空'}, 400

        created_count = 0
        results = []

        for emp_data in employees_data:
            try:
                if not emp_data.get('name'):
                    results.append({'name': emp_data.get('name', ''), 'reason': '姓名不能为空'})
                    continue

                if emp_data.get('mobile') and Employee.query.filter_by(mobile=emp_data['mobile']).first():
                    results.append({'name': emp_data['name'], 'reason': '手机号已存在'})
                    continue

                if emp_data.get('email') and Employee.query.filter_by(email=emp_data['email']).first():
                    results.append({'name': emp_data['name'], 'reason': '邮箱已存在'})
                    continue

                employment_date = None
                if emp_data.get('employment_date'):
                    employment_date = datetime.strptime(emp_data['employment_date'], '%Y-%m-%d').date()

                employee = Employee(
                    name=emp_data['name'],
                    mobile=emp_data.get('mobile') or None,
                    email=emp_data.get('email') or None,
                    department_id=emp_data.get('department_id') or None,
                    position=emp_data.get('position') or None,
                    employment_date=employment_date,
                    status=emp_data.get('status', 1)
                )
                db.session.add(employee)
                created_count += 1
            except Exception:
                results.append({'name': emp_data.get('name', ''), 'reason': '数据格式错误'})

        db.session.commit()

        return {
            'success': True,
            'data': {
                'created_count': created_count,
                'failed_count': len(employees_data) - created_count,
                'failures': results
            }
        }, 201

    @staticmethod
    def _format_employee(emp):
        return {
            'id': emp.id,
            'name': emp.name,
            'mobile': emp.mobile,
            'email': emp.email,
            'department_id': emp.department_id,
            'position': emp.position,
            'employment_date': emp.employment_date.isoformat() if emp.employment_date else None,
            'status': emp.status,
            'created_at': emp.created_at.isoformat() if emp.created_at else None,
            'updated_at': emp.updated_at.isoformat() if emp.updated_at else None
        }

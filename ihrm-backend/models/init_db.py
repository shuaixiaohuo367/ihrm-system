from config.app import create_app, db
from models.models import User, Department, Position, PerformanceTemplate

def init_db():
    app = create_app()
    with app.app_context():
        db.create_all()
        
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                name='系统管理员',
                email='admin@ihrm.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
        
        if not Department.query.filter_by(code='RD').first():
            dept1 = Department(name='研发部', code='RD')
            dept2 = Department(name='产品部', code='PM')
            dept3 = Department(name='测试部', code='QA')
            dept4 = Department(name='前端组', code='FE', parent_id=1)
            dept5 = Department(name='后端组', code='BE', parent_id=1)
            db.session.add_all([dept1, dept2, dept3, dept4, dept5])
        
        if not Position.query.filter_by(code='SE').first():
            pos1 = Position(name='软件工程师', code='SE', department_id=1)
            pos2 = Position(name='高级工程师', code='SSE', department_id=1)
            pos3 = Position(name='产品经理', code='PM', department_id=2)
            pos4 = Position(name='测试工程师', code='QE', department_id=3)
            db.session.add_all([pos1, pos2, pos3, pos4])
        
        if not PerformanceTemplate.query.filter_by(name='季度考核模板').first():
            template1 = PerformanceTemplate(
                name='季度考核模板',
                description='用于季度绩效评估',
                category='quarterly',
                max_score=100
            )
            template2 = PerformanceTemplate(
                name='年度考核模板',
                description='用于年度绩效评估',
                category='yearly',
                max_score=100
            )
            db.session.add_all([template1, template2])
        
        db.session.commit()
        print('Database initialized successfully!')

if __name__ == '__main__':
    init_db()

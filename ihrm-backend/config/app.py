from flask import Flask
from flask_cors import CORS
from config.settings import config
from config.extensions import db, jwt, migrate

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    from api.auth import auth_bp
    from api.employee import employee_bp
    from api.organization import organization_bp
    from api.performance import performance_bp

    app.register_blueprint(auth_bp, url_prefix='/api/v1')
    app.register_blueprint(employee_bp, url_prefix='/api/v1/employees')
    app.register_blueprint(organization_bp, url_prefix='/api/v1')
    app.register_blueprint(performance_bp, url_prefix='/api/v1/performance')

    @app.route('/health')
    def health_check():
        return {'status': 'healthy', 'service': 'iHRM API'}, 200

    return app

from datetime import datetime, timedelta
from flask_jwt_extended import create_access_token, create_refresh_token
from models.models import User, RefreshToken
from config.app import db


class AuthService:

    @staticmethod
    def login(username, password):
        if not username or not password:
            return {'success': False, 'message': '参数不能为空'}, 400

        user = User.query.filter_by(username=username).first()
        if not user:
            return {'success': False, 'message': '用户不存在'}, 404

        if not user.check_password(password):
            return {'success': False, 'message': '密码错误'}, 401

        if user.status != 1:
            return {'success': False, 'message': '用户已被禁用'}, 401

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        refresh_token_record = RefreshToken(
            user_id=user.id,
            token=refresh_token,
            expires_at=datetime.now() + timedelta(days=7)
        )
        db.session.add(refresh_token_record)
        db.session.commit()

        return {
            'success': True,
            'data': {
                'token': access_token,
                'refresh_token': refresh_token,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'name': user.name,
                    'role': user.role
                }
            }
        }, 200

    @staticmethod
    def logout(user_id):
        RefreshToken.query.filter_by(user_id=user_id).delete()
        db.session.commit()
        return {'success': True, 'message': '退出成功'}, 200

    @staticmethod
    def refresh_token(user_id):
        user = User.query.get(user_id)
        if not user:
            return {'success': False, 'message': '用户不存在'}, 404

        access_token = create_access_token(identity=str(user.id))
        return {'success': True, 'data': {'token': access_token}}, 200

    @staticmethod
    def verify_token(user_id):
        user = User.query.get(user_id)
        if not user:
            return {'success': False, 'message': '用户不存在'}, 404

        return {
            'success': True,
            'data': {
                'user_id': user.id,
                'username': user.username,
                'name': user.name
            }
        }, 200

    @staticmethod
    def get_current_user(user_id):
        user = User.query.get(user_id)
        if not user:
            return {'success': False, 'message': '用户不存在'}, 404

        return {
            'success': True,
            'data': {
                'id': user.id,
                'username': user.username,
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'status': user.status,
                'created_at': user.created_at.isoformat() if user.created_at else None
            }
        }, 200

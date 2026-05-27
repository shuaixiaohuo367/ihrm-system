from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)
from datetime import datetime, timedelta
from models.models import User, RefreshToken
from config.app import db
import uuid

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({
            'success': False,
            'message': '参数不能为空'
        }), 400

    user = User.query.filter_by(username=username).first()

    if not user:
        return jsonify({
            'success': False,
            'message': '用户不存在'
        }), 404

    if not user.check_password(password):
        return jsonify({
            'success': False,
            'message': '密码错误'
        }), 401

    if user.status != 1:
        return jsonify({
            'success': False,
            'message': '用户已被禁用'
        }), 401

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    
    refresh_token_record = RefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.now() + timedelta(days=7)
    )
    db.session.add(refresh_token_record)
    db.session.commit()

    return jsonify({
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
    }), 200

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    current_user_id = int(get_jwt_identity())
    
    RefreshToken.query.filter_by(user_id=current_user_id).delete()
    db.session.commit()

    return jsonify({
        'success': True,
        'message': '退出成功'
    }), 200

@auth_bp.route('/token/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh_token():
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({
            'success': False,
            'message': '用户不存在'
        }), 404

    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        'success': True,
        'data': {
            'token': access_token
        }
    }), 200

@auth_bp.route('/token/verify', methods=['GET'])
@jwt_required()
def verify_token():
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({
            'success': False,
            'message': '用户不存在'
        }), 404

    return jsonify({
        'success': True,
        'data': {
            'user_id': user.id,
            'username': user.username,
            'name': user.name
        }
    }), 200

@auth_bp.route('/user/current', methods=['GET'])
@jwt_required()
def get_current_user():
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({
            'success': False,
            'message': '用户不存在'
        }), 404

    return jsonify({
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
    }), 200

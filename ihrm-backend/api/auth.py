from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.auth_service import AuthService

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    result, status = AuthService.login(data.get('username'), data.get('password'))
    return jsonify(result), status


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    user_id = int(get_jwt_identity())
    result, status = AuthService.logout(user_id)
    return jsonify(result), status


@auth_bp.route('/token/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh_token():
    user_id = int(get_jwt_identity())
    result, status = AuthService.refresh_token(user_id)
    return jsonify(result), status


@auth_bp.route('/token/verify', methods=['GET'])
@jwt_required()
def verify_token():
    user_id = int(get_jwt_identity())
    result, status = AuthService.verify_token(user_id)
    return jsonify(result), status


@auth_bp.route('/user/current', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = int(get_jwt_identity())
    result, status = AuthService.get_current_user(user_id)
    return jsonify(result), status

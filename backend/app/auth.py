from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db, limiter
from app.models import User
from datetime import datetime, timedelta
import re
from sqlalchemy import or_

auth_bp = Blueprint('auth', __name__)

def validate_email(email):
    """邮箱验证"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """密码强度验证（等保三级要求）"""
    if len(password) < 8:
        return False, "密码长度至少8位"
    if not re.search(r'[A-Z]', password):
        return False, "密码必须包含大写字母"
    if not re.search(r'[a-z]', password):
        return False, "密码必须包含小写字母"
    if not re.search(r'\d', password):
        return False, "密码必须包含数字"
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "密码必须包含特殊字符"
    return True, "密码符合要求"

@auth_bp.route('/register', methods=['POST'])
@limiter.limit("5 per minute")
def register():
    """用户注册"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'error': '缺少必要参数'}), 400
    
    # 验证邮箱格式
    if not validate_email(data['email']):
        return jsonify({'error': '邮箱格式不正确'}), 400
    
    # 验证密码强度
    is_valid, message = validate_password(data['password'])
    if not is_valid:
        return jsonify({'error': message}), 400
    
    # 检查用户是否存在
    if User.query.filter(or_(User.username == data['username'], 
                           User.email == data['email'])).first():
        return jsonify({'error': '用户名或邮箱已存在'}), 409
    
    # 创建新用户
    try:
        user = User(
            username=data['username'],
            email=data['email']
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': '注册成功',
            'user': user.to_dict()
        }), 201
    except Exception as e:
        current_app.logger.error(f'注册失败: {str(e)}')
        db.session.rollback()
        return jsonify({'error': '注册失败'}), 500

@auth_bp.route('/login', methods=['POST'])
@limiter.limit("10 per minute")
def login():
    """用户登录"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': '缺少用户名或密码'}), 400
    
    # 查找用户
    user = User.query.filter_by(username=data['username']).first()
    if not user:
        user = User.query.filter_by(email=data['username']).first()
    
    # 检查账户状态
    if not user or not user.is_active:
        return jsonify({'error': '用户名或密码错误'}), 401
    
    # 检查账户是否被锁定
    if user.locked_until and user.locked_until > datetime.utcnow():
        return jsonify({'error': '账户已被锁定，请稍后再试'}), 423
    
    # 验证密码
    if user and user.check_password(data['password']):
        # 重置登录尝试次数
        user.login_attempts = 0
        user.locked_until = None
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # 创建访问令牌
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'username': user.username}
        )
        
        return jsonify({
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
    else:
        # 增加登录尝试次数
        user.login_attempts += 1
        if user.login_attempts >= 5:
            user.locked_until = datetime.utcnow() + timedelta(minutes=30)
        db.session.commit()
        
        return jsonify({'error': '用户名或密码错误'}), 401

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """用户登出"""
    # JWT是无状态的，客户端需要删除token
    return jsonify({'message': '登出成功'}), 200

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """获取用户信息"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify({'user': user.to_dict()}), 200
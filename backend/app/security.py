from flask import request, jsonify
from functools import wraps
import time

def rate_limit(max_requests, time_window):
    """接口限流"""
    requests = {}
    
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            ip = request.remote_addr
            now = time.time()
            
            # 清理过期请求
            requests[ip] = [req_time for req_time in requests.get(ip, []) 
                           if now - req_time < time_window]
            
            if len(requests.get(ip, [])) >= max_requests:
                return jsonify({'error': '请求过于频繁，请稍后再试'}), 429
            
            requests.setdefault(ip, []).append(now)
            return f(*args, **kwargs)
        return wrapped
    return decorator

def xss_protection(f):
    """XSS防护"""
    @wraps(f)
    def wrapped(*args, **kwargs):
        # 检查请求头
        if request.method == 'POST':
            content_type = request.headers.get('Content-Type', '')
            if 'application/json' not in content_type:
                return jsonify({'error': '只接受JSON格式请求'}), 400
        
        # 执行原始函数
        response = f(*args, **kwargs)
        
        # 添加安全头
        if isinstance(response, tuple):
            response, status = response
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response, status
        
        return response
    return wrapped
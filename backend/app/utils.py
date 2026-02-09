import re
import html

def sanitize_input(text):
    """输入净化，防止XSS攻击"""
    if not text:
        return ""
    
    # 移除危险字符
    text = html.escape(text)
    # 移除脚本标签
    text = re.sub(r'<script.*?>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    # 移除其他危险标签
    text = re.sub(r'<.*?javascript:.*?>', '', text, flags=re.IGNORECASE)
    
    return text

def validate_json_structure(data, required_fields):
    """验证JSON结构"""
    if not isinstance(data, dict):
        return False
    
    for field in required_fields:
        if field not in data:
            return False
    
    return True
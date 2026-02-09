from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db, limiter
from app.models import User, ReadingSession
import json
import requests
from datetime import datetime
import uuid

ai_bp = Blueprint('ai', __name__)

class DeepSeekService:
    def __init__(self, api_key, api_url):
        self.api_key = api_key
        self.api_url = api_url
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
    
    def generate_english_article(self, difficulty='intermediate', topic=None):
        """生成英语文章"""
        prompt = f"""Generate a {difficulty} level English reading comprehension article.
        Requirements:
        1. Article length: 300-500 words
        2. Include an engaging title
        3. Suitable for English learners
        4. Clear structure with paragraphs
        5. Include some challenging vocabulary
        """
        
        if topic:
            prompt += f"\nTopic: {topic}"
        
        messages = [
            {"role": "system", "content": "You are an English teaching assistant."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 1500
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                current_app.logger.error(f'DeepSeek API error: {response.text}')
                return None
        except Exception as e:
            current_app.logger.error(f'DeepSeek API call failed: {str(e)}')
            return None
    
    def generate_questions(self, article_text):
        """生成阅读理解问题"""
        prompt = f"""Based on the following article, generate 5 reading comprehension questions with multiple choice answers.
        Provide the questions in JSON format with the following structure:
        {{
            "questions": [
                {{
                    "id": 1,
                    "question": "question text",
                    "options": ["A. option1", "B. option2", "C. option3", "D. option4"],
                    "correct_answer": "A",
                    "explanation": "Detailed explanation of why this is correct"
                }}
            ]
        }}
        
        Article:
        {article_text}
        """
        
        messages = [
            {"role": "system", "content": "You are an English test creator."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": messages,
                    "temperature": 0.3,
                    "response_format": {"type": "json_object"}
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                current_app.logger.error(f'DeepSeek API error for questions: {response.text}')
                return None
        except Exception as e:
            current_app.logger.error(f'DeepSeek API call failed: {str(e)}')
            return None
    
    def translate_to_chinese(self, text):
        """翻译成中文"""
        prompt = f"""Translate the following English text to Chinese:
        
        {text}
        
        Provide only the Chinese translation without any additional text."""
        
        messages = [
            {"role": "system", "content": "You are a professional translator."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": messages,
                    "temperature": 0.1
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                current_app.logger.error(f'DeepSeek API error for translation: {response.text}')
                return None
        except Exception as e:
            current_app.logger.error(f'DeepSeek API call failed: {str(e)}')
            return None

@ai_bp.route('/generate-article', methods=['POST'])
@jwt_required()
@limiter.limit("10 per hour")
def generate_article():
    """生成新的阅读理解文章"""
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    
    difficulty = data.get('difficulty', 'intermediate')
    topic = data.get('topic')
    
    # 初始化DeepSeek服务
    deepseek = DeepSeekService(
        api_key=current_app.config['DEEPSEEK_API_KEY'],
        api_url=current_app.config['DEEPSEEK_API_URL']
    )
    
    # 生成文章
    article_content = deepseek.generate_english_article(difficulty, topic)
    if not article_content:
        return jsonify({'error': '生成文章失败'}), 500
    
    # 生成问题
    questions_json = deepseek.generate_questions(article_content)
    if not questions_json:
        return jsonify({'error': '生成问题失败'}), 500
    
    try:
        questions_data = json.loads(questions_json)
    except json.JSONDecodeError:
        return jsonify({'error': '问题数据格式错误'}), 500
    
    # 创建阅读会话
    session = ReadingSession(
        user_id=user_id,
        article_text=article_content,
        article_title=article_content.split('\n')[0] if '\n' in article_content else 'Untitled',
        questions=json.dumps(questions_data['questions'], ensure_ascii=False),
        created_at=datetime.utcnow()
    )
    
    db.session.add(session)
    db.session.commit()
    
    return jsonify({
        'session_id': session.id,
        'article': article_content,
        'questions': questions_data['questions']
    }), 200

@ai_bp.route('/submit-answers', methods=['POST'])
@jwt_required()
def submit_answers():
    """提交答案并获取解析"""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or 'session_id' not in data or 'answers' not in data:
        return jsonify({'error': '缺少必要参数'}), 400
    
    # 获取会话
    session = ReadingSession.query.filter_by(
        id=data['session_id'],
        user_id=user_id
    ).first()
    
    if not session:
        return jsonify({'error': '会话不存在'}), 404
    
    # 保存用户答案
    session.user_answers = json.dumps(data['answers'], ensure_ascii=False)
    session.completed_at = datetime.utcnow()
    
    # 计算分数
    questions = json.loads(session.questions)
    correct_count = 0
    
    for q in questions:
        user_answer = data['answers'].get(str(q['id']))
        if user_answer == q['correct_answer']:
            correct_count += 1
    
    session.score = (correct_count / len(questions)) * 100 if questions else 0
    
    # 获取中文翻译
    deepseek = DeepSeekService(
        api_key=current_app.config['DEEPSEEK_API_KEY'],
        api_url=current_app.config['DEEPSEEK_API_URL']
    )
    
    translation = deepseek.translate_to_chinese(session.article_text)
    
    db.session.commit()
    
    return jsonify({
        'score': session.score,
        'correct_count': correct_count,
        'total_questions': len(questions),
        'translation': translation,
        'questions': questions  # 包含答案和解析
    }), 200

@ai_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    """获取用户历史记录"""
    user_id = get_jwt_identity()
    
    sessions = ReadingSession.query.filter_by(user_id=user_id)\
        .order_by(ReadingSession.created_at.desc())\
        .limit(20)\
        .all()
    
    history = []
    for session in sessions:
        history.append({
            'id': session.id,
            'title': session.article_title,
            'created_at': session.created_at.isoformat() if session.created_at else None,
            'completed_at': session.completed_at.isoformat() if session.completed_at else None,
            'score': session.score
        })
    
    return jsonify({'history': history}), 200
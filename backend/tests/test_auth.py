# backend/tests/test_auth.py
import unittest
from app import create_app, db
from app.models import User

class AuthTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('config.TestConfig')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        self.client = self.app.test_client()
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_register(self):
        response = self.client.post('/api/auth/register', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test123!@#'
        })
        self.assertEqual(response.status_code, 201)
    
    def test_login(self):
        # 先注册
        self.client.post('/api/auth/register', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test123!@#'
        })
        
        # 再登录
        response = self.client.post('/api/auth/login', json={
            'username': 'testuser',
            'password': 'Test123!@#'
        })
        self.assertEqual(response.status_code, 200)
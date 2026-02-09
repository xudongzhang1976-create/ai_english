from datetime import datetime
from app import db

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    resource = db.Column(db.String(100))
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20))  # success, failure
    details = db.Column(db.Text)
    
    user = db.relationship('User', backref=db.backref('audit_logs', lazy=True))

def log_audit(user_id, action, resource=None, status='success', details=None, request=None):
    """记录审计日志"""
    log = AuditLog(
        user_id=user_id,
        action=action,
        resource=resource,
        status=status,
        details=details,
        ip_address=request.remote_addr if request else None,
        user_agent=request.headers.get('User-Agent') if request else None,
        timestamp=datetime.utcnow()
    )
    
    db.session.add(log)
    db.session.commit()
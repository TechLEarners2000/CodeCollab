import os
import base64
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class TokenVault:
    def __init__(self):
        self.encryption_key = self._get_or_create_key()
        self.fernet = Fernet(self.encryption_key)
    
    def _get_or_create_key(self):
        secret = os.environ.get('ENCRYPTION_SECRET', os.environ.get('SESSION_SECRET', 'default-secret-key'))
        salt = os.environ.get('ENCRYPTION_SALT', 'uiwa-bot-salt').encode()
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(secret.encode()))
        return key
    
    def encrypt(self, plaintext):
        if not plaintext:
            return None
        return self.fernet.encrypt(plaintext.encode()).decode()
    
    def decrypt(self, ciphertext):
        if not ciphertext:
            return None
        return self.fernet.decrypt(ciphertext.encode()).decode()
    
    def hash_token(self, token):
        return hashlib.sha256(token.encode()).hexdigest()
    
    def store_token(self, user_id, service='zoho', access_token=None, refresh_token=None, expires_in=3600, scope=None):
        from models import ZohoToken, db
        from datetime import datetime, timedelta
        
        encrypted_access = self.encrypt(access_token) if access_token else None
        encrypted_refresh = self.encrypt(refresh_token) if refresh_token else None
        expires_at = datetime.utcnow() + timedelta(seconds=expires_in) if expires_in else None
        
        existing = ZohoToken.query.filter_by(user_id=user_id).first()
        
        if existing:
            if encrypted_access:
                existing.access_token = encrypted_access
            if encrypted_refresh:
                existing.refresh_token = encrypted_refresh
            if expires_at:
                existing.expires_at = expires_at
            if scope:
                existing.scope = scope
            existing.updated_at = datetime.utcnow()
        else:
            new_token = ZohoToken(
                user_id=user_id,
                access_token=encrypted_access or '',
                refresh_token=encrypted_refresh or '',
                expires_at=expires_at,
                scope=scope
            )
            db.session.add(new_token)
        
        db.session.commit()
        return True
    
    def get_token(self, user_id, token_type='access'):
        from models import ZohoToken
        from datetime import datetime
        
        token_record = ZohoToken.query.filter_by(user_id=user_id).first()
        
        if not token_record:
            return None
        
        if token_type == 'access':
            if token_record.expires_at and token_record.expires_at < datetime.utcnow():
                return None
            return self.decrypt(token_record.access_token) if token_record.access_token else None
        elif token_type == 'refresh':
            return self.decrypt(token_record.refresh_token) if token_record.refresh_token else None
        
        return None
    
    def get_valid_access_token(self, user_id, zoho_oauth_instance=None):
        from models import ZohoToken
        from datetime import datetime
        
        token_record = ZohoToken.query.filter_by(user_id=user_id).first()
        
        if not token_record:
            return None
        
        if token_record.expires_at and token_record.expires_at > datetime.utcnow():
            return self.decrypt(token_record.access_token)
        
        if token_record.refresh_token and zoho_oauth_instance:
            refresh_token = self.decrypt(token_record.refresh_token)
            new_tokens = zoho_oauth_instance.refresh_access_token(refresh_token)
            
            if 'access_token' in new_tokens:
                self.store_token(
                    user_id=user_id,
                    access_token=new_tokens['access_token'],
                    expires_in=new_tokens.get('expires_in', 3600)
                )
                return new_tokens['access_token']
        
        return None

vault = TokenVault()

"""OAuth token rotation and refresh management"""

import time
from datetime import datetime, timedelta
from modules.encryption import encryption
from modules.zoho_oauth import zoho_oauth

class OAuthTokenManager:
    def __init__(self, refresh_threshold=300):
        """
        Manage OAuth tokens with automatic refresh
        refresh_threshold: refresh token if expiring within N seconds (default: 5 minutes)
        """
        self.refresh_threshold = refresh_threshold
        self.token_cache = {}
    
    def get_valid_token(self, user_id):
        """Get a valid access token, refreshing if needed"""
        try:
            import json
            tokens_data = encryption.retrieve_tokens(user_id)
            if not tokens_data:
                return None
            
            # Parse tokens if string
            if isinstance(tokens_data, str):
                tokens = json.loads(tokens_data)
            else:
                tokens = tokens_data
            
            # Check if token is expiring soon
            if self._is_token_expiring(tokens):
                refreshed = self.refresh_token(user_id, tokens.get('refresh_token'))
                if refreshed:
                    return refreshed.get('access_token')
            
            return tokens.get('access_token')
        except Exception as e:
            print(f"Error getting valid token for user {user_id}: {e}")
            return None
    
    def _is_token_expiring(self, tokens):
        """Check if token is expiring within threshold"""
        try:
            if not tokens.get('expires_at'):
                return False
            
            expires_at = datetime.fromisoformat(tokens['expires_at'])
            time_until_expiry = (expires_at - datetime.now()).total_seconds()
            
            return time_until_expiry < self.refresh_threshold
        except Exception:
            return True
    
    def refresh_token(self, user_id, refresh_token):
        """Refresh OAuth token"""
        try:
            result = zoho_oauth.refresh_access_token(refresh_token)
            
            if 'error' in result:
                print(f"Token refresh failed for user {user_id}: {result['error']}")
                return None
            
            # Store refreshed token
            new_tokens = {
                'access_token': result['access_token'],
                'refresh_token': refresh_token,  # Refresh token usually stays same
                'expires_at': (datetime.now() + timedelta(seconds=result.get('expires_in', 3600))).isoformat()
            }
            
            encryption.store_tokens(user_id, new_tokens)
            
            print(f"Token refreshed successfully for user {user_id}")
            return new_tokens
        
        except Exception as e:
            print(f"Error refreshing token for user {user_id}: {e}")
            return None
    
    def rotate_master_key(self, old_key, new_key):
        """Rotate encryption master key - re-encrypt all tokens"""
        try:
            # Get all users (would need DB query in production)
            # For now, implement placeholder
            print("Master key rotation initiated")
            return True
        except Exception as e:
            print(f"Master key rotation failed: {e}")
            return False
    
    def get_token_expiry_time(self, user_id):
        """Get when token expires"""
        try:
            import json
            tokens_data = encryption.retrieve_tokens(user_id)
            if not tokens_data:
                return None
            
            if isinstance(tokens_data, str):
                tokens = json.loads(tokens_data)
            else:
                tokens = tokens_data
            
            if tokens.get('expires_at'):
                expires_at = datetime.fromisoformat(tokens['expires_at'])
                return {
                    'expires_at': expires_at.isoformat(),
                    'seconds_until_expiry': (expires_at - datetime.now()).total_seconds(),
                    'is_expired': expires_at < datetime.now(),
                    'is_expiring_soon': self._is_token_expiring(tokens)
                }
            
            return None
        except Exception as e:
            print(f"Error getting token expiry for user {user_id}: {e}")
            return None

oauth_token_manager = OAuthTokenManager()

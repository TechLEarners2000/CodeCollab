import os
import requests
from datetime import datetime, timedelta
from urllib.parse import urlencode

class ZohoOAuth:
    def __init__(self):
        self.client_id = os.environ.get('ZOHO_CLIENT_ID')
        self.client_secret = os.environ.get('ZOHO_CLIENT_SECRET')
        self.redirect_uri = os.environ.get('ZOHO_REDIRECT_URI', 'http://localhost:5000/zoho/callback')
        self.accounts_url = os.environ.get('ZOHO_ACCOUNTS_URL', 'https://accounts.zoho.com')
        
        self.scopes = [
            'ZohoCliq.Channels.ALL',
            'ZohoCliq.Bots.ALL',
            'ZohoCliq.Messages.ALL',
            'ZohoProjects.tasks.ALL',
            'ZohoProjects.projects.READ',
            'ZohoCalendar.calendar.ALL',
            'ZohoCalendar.event.ALL',
            'WorkDrive.files.ALL',
            'WorkDrive.folders.ALL'
        ]
    
    def get_authorization_url(self, state=None):
        if not self.client_id:
            return {'error': 'ZOHO_CLIENT_ID not configured'}
        
        params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'response_type': 'code',
            'scope': ','.join(self.scopes),
            'access_type': 'offline',
            'prompt': 'consent'
        }
        
        if state:
            params['state'] = state
        
        auth_url = f"{self.accounts_url}/oauth/v2/auth?{urlencode(params)}"
        return {'authorization_url': auth_url}
    
    def exchange_code_for_tokens(self, code):
        if not self.client_id or not self.client_secret:
            return {'error': 'Zoho OAuth credentials not configured'}
        
        token_url = f"{self.accounts_url}/oauth/v2/token"
        
        data = {
            'grant_type': 'authorization_code',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'redirect_uri': self.redirect_uri,
            'code': code
        }
        
        try:
            response = requests.post(token_url, data=data)
            response.raise_for_status()
            tokens = response.json()
            
            return {
                'access_token': tokens.get('access_token'),
                'refresh_token': tokens.get('refresh_token'),
                'expires_in': tokens.get('expires_in', 3600),
                'token_type': tokens.get('token_type', 'Bearer'),
                'scope': tokens.get('scope')
            }
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Token exchange failed: {str(e)}'}
    
    def refresh_access_token(self, refresh_token):
        if not self.client_id or not self.client_secret:
            return {'error': 'Zoho OAuth credentials not configured'}
        
        token_url = f"{self.accounts_url}/oauth/v2/token"
        
        data = {
            'grant_type': 'refresh_token',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'refresh_token': refresh_token
        }
        
        try:
            response = requests.post(token_url, data=data)
            response.raise_for_status()
            tokens = response.json()
            
            return {
                'access_token': tokens.get('access_token'),
                'expires_in': tokens.get('expires_in', 3600),
                'token_type': tokens.get('token_type', 'Bearer')
            }
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Token refresh failed: {str(e)}'}
    
    def revoke_token(self, token):
        revoke_url = f"{self.accounts_url}/oauth/v2/token/revoke"
        
        try:
            response = requests.post(revoke_url, params={'token': token})
            return {'success': response.status_code == 200}
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Token revocation failed: {str(e)}'}
    
    def is_configured(self):
        return bool(self.client_id and self.client_secret)

zoho_oauth = ZohoOAuth()

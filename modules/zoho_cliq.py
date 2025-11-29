import os
import requests
from datetime import datetime

class ZohoCliqClient:
    def __init__(self):
        self.base_url = os.environ.get('ZOHO_CLIQ_API_URL', 'https://cliq.zoho.com/api/v2')
        self.bot_token = os.environ.get('ZOHO_CLIQ_BOT_TOKEN')
    
    def _get_headers(self, access_token=None):
        token = access_token or self.bot_token
        if not token:
            return None
        return {
            'Authorization': f'Zoho-oauthtoken {token}',
            'Content-Type': 'application/json'
        }
    
    def send_message(self, channel_id, message, access_token=None):
        headers = self._get_headers(access_token)
        if not headers:
            return {'error': 'No access token available'}
        
        url = f"{self.base_url}/channels/{channel_id}/message"
        
        payload = {
            'text': message
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to send message: {str(e)}'}
    
    def send_bot_message(self, channel_id, message, card=None):
        headers = self._get_headers()
        if not headers:
            return {'error': 'Bot token not configured'}
        
        url = f"{self.base_url}/bots/message"
        
        payload = {
            'channel': {'id': channel_id},
            'text': message
        }
        
        if card:
            payload['card'] = card
        
        try:
            response = requests.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to send bot message: {str(e)}'}
    
    def send_direct_message(self, user_id, message, access_token=None):
        headers = self._get_headers(access_token)
        if not headers:
            return {'error': 'No access token available'}
        
        url = f"{self.base_url}/buddies/{user_id}/message"
        
        payload = {
            'text': message
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to send direct message: {str(e)}'}
    
    def get_channels(self, access_token=None):
        headers = self._get_headers(access_token)
        if not headers:
            return {'error': 'No access token available'}
        
        url = f"{self.base_url}/channels"
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to get channels: {str(e)}'}
    
    def create_card(self, title, content, buttons=None):
        card = {
            'title': title,
            'theme': 'modern-inline',
            'sections': [
                {
                    'id': 1,
                    'elements': [
                        {
                            'type': 'text',
                            'text': content
                        }
                    ]
                }
            ]
        }
        
        if buttons:
            card['buttons'] = buttons
        
        return card
    
    def create_task_card(self, task_data):
        deadline_text = f"\n**Deadline:** {task_data.get('deadline', 'Not set')}" if task_data.get('deadline') else ""
        
        return self.create_card(
            title=f"📋 Task Created: {task_data.get('title', 'New Task')}",
            content=f"""**Assignee:** {task_data.get('assignee', 'Unassigned')}
**Status:** {task_data.get('status', 'Pending')}
**Priority:** {task_data.get('priority', 'Medium')}{deadline_text}""",
            buttons=[
                {
                    'label': 'View Task',
                    'action': {
                        'type': 'invoke.function',
                        'data': {'task_id': task_data.get('id')}
                    }
                },
                {
                    'label': 'Mark Complete',
                    'action': {
                        'type': 'invoke.function',
                        'data': {'action': 'complete', 'task_id': task_data.get('id')}
                    }
                }
            ]
        )
    
    def is_configured(self):
        return bool(self.bot_token)

zoho_cliq = ZohoCliqClient()

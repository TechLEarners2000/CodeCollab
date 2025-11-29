import os
import requests
from datetime import datetime

class ZohoWorkDriveClient:
    def __init__(self):
        self.base_url = os.environ.get('ZOHO_WORKDRIVE_API_URL', 'https://workdrive.zoho.com/api/v1')
        self.team_id = os.environ.get('ZOHO_WORKDRIVE_TEAM_ID')
    
    def _get_headers(self, access_token):
        return {
            'Authorization': f'Zoho-oauthtoken {access_token}',
            'Content-Type': 'application/json'
        }
    
    def get_team_folders(self, access_token):
        if not self.team_id:
            return {'error': 'ZOHO_WORKDRIVE_TEAM_ID not configured'}
        
        url = f"{self.base_url}/teams/{self.team_id}/folders"
        
        try:
            response = requests.get(url, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to get folders: {str(e)}'}
    
    def create_folder(self, access_token, parent_folder_id, folder_name):
        url = f"{self.base_url}/files"
        
        payload = {
            'data': {
                'attributes': {
                    'name': folder_name,
                    'parent_id': parent_folder_id,
                    'type': 'folder'
                },
                'type': 'files'
            }
        }
        
        try:
            response = requests.post(url, json=payload, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to create folder: {str(e)}'}
    
    def create_document(self, access_token, parent_folder_id, doc_name, content):
        url = f"{self.base_url}/files"
        
        payload = {
            'data': {
                'attributes': {
                    'name': doc_name,
                    'parent_id': parent_folder_id,
                    'type': 'document'
                },
                'type': 'files'
            }
        }
        
        try:
            response = requests.post(url, json=payload, headers=self._get_headers(access_token))
            response.raise_for_status()
            result = response.json()
            
            file_id = result.get('data', {}).get('id')
            
            if file_id and content:
                self.update_document_content(access_token, file_id, content)
            
            return {
                'file_id': file_id,
                'name': doc_name,
                'link': result.get('data', {}).get('attributes', {}).get('permalink')
            }
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to create document: {str(e)}'}
    
    def update_document_content(self, access_token, file_id, content):
        url = f"{self.base_url}/files/{file_id}/content"
        
        headers = self._get_headers(access_token)
        headers['Content-Type'] = 'text/plain'
        
        try:
            response = requests.put(url, data=content.encode('utf-8'), headers=headers)
            response.raise_for_status()
            return {'success': True}
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to update document: {str(e)}'}
    
    def get_file(self, access_token, file_id):
        url = f"{self.base_url}/files/{file_id}"
        
        try:
            response = requests.get(url, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to get file: {str(e)}'}
    
    def search_files(self, access_token, query, folder_id=None):
        if not self.team_id:
            return {'error': 'ZOHO_WORKDRIVE_TEAM_ID not configured'}
        
        url = f"{self.base_url}/files/search"
        
        params = {
            'team_id': self.team_id,
            'query': query
        }
        
        if folder_id:
            params['folder_id'] = folder_id
        
        try:
            response = requests.get(url, params=params, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to search files: {str(e)}'}
    
    def save_meeting_summary(self, access_token, folder_id, meeting_title, summary_data):
        doc_name = f"Meeting Summary - {meeting_title} - {datetime.now().strftime('%Y-%m-%d')}"
        
        content = f"""# {meeting_title}
**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Summary
{chr(10).join(['- ' + item for item in summary_data.get('bullet_summary', [])])}

## Key Decisions
{chr(10).join(['- ' + item for item in summary_data.get('key_decisions', [])])}

## Action Items
{chr(10).join(['- ' + item.get('task', '') + ' (' + item.get('assignee', 'Unassigned') + ')' for item in summary_data.get('action_items', [])])}

---
*Generated by UIWA Bot*
"""
        
        return self.create_document(access_token, folder_id, doc_name, content)
    
    def save_knowledge_article(self, access_token, folder_id, title, content, category='General'):
        doc_name = f"KB - {category} - {title}"
        
        formatted_content = f"""# {title}
**Category:** {category}
**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

{content}

---
*Auto-extracted by UIWA Bot Knowledge Base*
"""
        
        return self.create_document(access_token, folder_id, doc_name, formatted_content)
    
    def is_configured(self):
        return bool(self.team_id)

zoho_workdrive = ZohoWorkDriveClient()

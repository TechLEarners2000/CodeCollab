import os
import requests
from datetime import datetime

class ZohoProjectsClient:
    def __init__(self):
        self.base_url = os.environ.get('ZOHO_PROJECTS_API_URL', 'https://projectsapi.zoho.com/restapi')
        self.portal_id = os.environ.get('ZOHO_PORTAL_ID')
    
    def _get_headers(self, access_token):
        return {
            'Authorization': f'Zoho-oauthtoken {access_token}',
            'Content-Type': 'application/json'
        }
    
    def get_projects(self, access_token):
        if not self.portal_id:
            return {'error': 'ZOHO_PORTAL_ID not configured'}
        
        url = f"{self.base_url}/portal/{self.portal_id}/projects/"
        
        try:
            response = requests.get(url, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to get projects: {str(e)}'}
    
    def create_task(self, access_token, project_id, task_data):
        if not self.portal_id:
            return {'error': 'ZOHO_PORTAL_ID not configured'}
        
        url = f"{self.base_url}/portal/{self.portal_id}/projects/{project_id}/tasks/"
        
        payload = {
            'name': task_data.get('title'),
            'description': task_data.get('description', ''),
            'priority': task_data.get('priority', 'None'),
            'start_date': task_data.get('start_date'),
            'end_date': task_data.get('deadline')
        }
        
        if task_data.get('assignee_id'):
            payload['person_responsible'] = task_data.get('assignee_id')
        
        try:
            response = requests.post(url, json=payload, headers=self._get_headers(access_token))
            response.raise_for_status()
            result = response.json()
            
            return {
                'zoho_task_id': result.get('tasks', [{}])[0].get('id_string'),
                'link': result.get('tasks', [{}])[0].get('link', {}).get('self', {}).get('url')
            }
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to create task: {str(e)}'}
    
    def update_task(self, access_token, project_id, task_id, updates):
        if not self.portal_id:
            return {'error': 'ZOHO_PORTAL_ID not configured'}
        
        url = f"{self.base_url}/portal/{self.portal_id}/projects/{project_id}/tasks/{task_id}/"
        
        try:
            response = requests.post(url, json=updates, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to update task: {str(e)}'}
    
    def get_task(self, access_token, project_id, task_id):
        if not self.portal_id:
            return {'error': 'ZOHO_PORTAL_ID not configured'}
        
        url = f"{self.base_url}/portal/{self.portal_id}/projects/{project_id}/tasks/{task_id}/"
        
        try:
            response = requests.get(url, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to get task: {str(e)}'}
    
    def get_tasks_by_user(self, access_token, user_id):
        if not self.portal_id:
            return {'error': 'ZOHO_PORTAL_ID not configured'}
        
        url = f"{self.base_url}/portal/{self.portal_id}/tasks/"
        params = {
            'owner': user_id,
            'status': 'open'
        }
        
        try:
            response = requests.get(url, params=params, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to get tasks: {str(e)}'}
    
    def complete_task(self, access_token, project_id, task_id):
        return self.update_task(access_token, project_id, task_id, {'status': 'completed'})
    
    def is_configured(self):
        return bool(self.portal_id)

zoho_projects = ZohoProjectsClient()

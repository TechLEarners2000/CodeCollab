import os
import time
import json
from datetime import datetime
from modules.zoho_projects import zoho_projects
from modules.error_queue import error_queue

class ZohoProjectsSync:
    def __init__(self):
        self.projects_cache = {}
        self.sync_interval = 300  # 5 minutes
    
    def sync_task_to_zoho(self, task_data, user_id, encryption=None):
        """Sync a local task to Zoho Projects"""
        try:
            if not encryption:
                return {
                    'error': 'Encryption module not available',
                    'queued': True
                }
            
            tokens_data = encryption.retrieve_tokens(user_id)
            if not tokens_data:
                return {
                    'error': 'No Zoho authorization found',
                    'queued': True
                }
            
            # Parse tokens if it's a string
            if isinstance(tokens_data, str):
                tokens = json.loads(tokens_data)
            else:
                tokens = tokens_data
            
            if not tokens or not tokens.get('access_token'):
                return {
                    'error': 'No access token found',
                    'queued': True
                }
            
            access_token = tokens['access_token']
            
            # Check if token expired
            if tokens.get('expires_at'):
                if datetime.fromisoformat(tokens['expires_at']) < datetime.now():
                    access_token = self._refresh_token(tokens.get('refresh_token'), user_id, encryption)
                    if not access_token:
                        return {'error': 'Token refresh failed', 'queued': True}
            
            # Get default project or use provided one
            project_id = task_data.get('zoho_project_id')
            if not project_id:
                projects = zoho_projects.get_projects(access_token)
                if 'error' in projects:
                    error_queue.enqueue('sync_task_to_zoho', task_data)
                    return {'queued': True, 'error': projects['error']}
                
                project_list = projects.get('projects', [])
                if not project_list:
                    return {'error': 'No projects found in Zoho'}
                
                first_project = project_list[0] if isinstance(project_list[0], dict) else {}
                project_id = first_project.get('id')
            
            # Create task in Zoho
            result = zoho_projects.create_task(access_token, project_id, {
                'title': task_data.get('title'),
                'description': task_data.get('description', f"Created by UIWA for {task_data.get('assignee')}"),
                'priority': self._map_priority(task_data.get('priority', 'medium')),
                'deadline': task_data.get('deadline'),
                'assignee_id': task_data.get('assignee')
            })
            
            if 'error' in result:
                error_queue.enqueue('sync_task_to_zoho', task_data)
                return {'queued': True, 'error': result['error']}
            
            return {
                'success': True,
                'zoho_task_id': result.get('zoho_task_id'),
                'zoho_link': result.get('link')
            }
        
        except Exception as e:
            print(f"Task sync to Zoho failed: {e}")
            error_queue.enqueue('sync_task_to_zoho', task_data)
            return {'queued': True, 'error': str(e)}
    
    def update_task_from_zoho(self, zoho_task_id, local_task_id, user_id, encryption=None):
        """Update local task status from Zoho"""
        try:
            if not encryption:
                return {'error': 'Encryption module not available'}
            
            tokens_data = encryption.retrieve_tokens(user_id)
            if not tokens_data:
                return {'error': 'No Zoho authorization'}
            
            # Parse tokens if it's a string
            if isinstance(tokens_data, str):
                tokens = json.loads(tokens_data)
            else:
                tokens = tokens_data
            
            access_token = tokens.get('access_token')
            
            # Fetch task from Zoho
            project_id = self._get_project_from_task(zoho_task_id, access_token)
            if not project_id:
                return {'error': 'Could not find project'}
            
            task_data = zoho_projects.get_task(access_token, project_id, zoho_task_id)
            if 'error' in task_data:
                return task_data
            
            # Update local task with Zoho status
            from models import Task, db
            task = Task.query.get(local_task_id)
            if task:
                task_info = task_data.get('task', {})
                task.status = self._map_zoho_status(task_info.get('status'))
                db.session.commit()
            
            return {'success': True, 'status': task.status if task else None}
        
        except Exception as e:
            print(f"Task update from Zoho failed: {e}")
            return {'error': str(e)}
    
    def process_zoho_webhook(self, webhook_data, user_id):
        """Handle incoming Zoho webhook for task updates"""
        try:
            event_type = webhook_data.get('event_type')
            task_id = webhook_data.get('entity_id')
            
            if event_type == 'task.updated':
                return self.update_task_from_zoho(task_id, None, user_id)
            
            elif event_type == 'task.completed':
                from models import Task, db
                # Find task by zoho_task_id and mark as completed
                task = Task.query.filter_by(zoho_task_id=task_id).first()
                if task:
                    task.status = 'completed'
                    db.session.commit()
                    return {'success': True}
            
            return {'status': 'processed'}
        
        except Exception as e:
            print(f"Webhook processing failed: {e}")
            return {'error': str(e)}
    
    def process_retry_queue(self):
        """Process failed sync jobs from queue"""
        pending_jobs = error_queue.get_pending_jobs()
        
        for job in pending_jobs:
            job_id = job['id']
            job_type = job['job_type']
            payload = job['payload']
            
            try:
                if job_type == 'sync_task_to_zoho':
                    result = self.sync_task_to_zoho(payload, payload.get('user_id'))
                    if 'success' in result:
                        error_queue.mark_success(job_id)
                    else:
                        error_queue.mark_retry(job_id, result.get('error', 'Unknown error'))
            
            except Exception as e:
                print(f"Retry job {job_id} failed: {e}")
                error_queue.mark_retry(job_id, str(e))
    
    def _refresh_token(self, refresh_token, user_id, encryption):
        """Refresh Zoho OAuth token"""
        from modules.zoho_oauth import zoho_oauth
        
        result = zoho_oauth.refresh_access_token(refresh_token)
        if 'error' in result:
            print(f"Token refresh failed: {result['error']}")
            return None
        
        # Update encrypted tokens
        if encryption:
            encryption.store_tokens(user_id, {
                'access_token': result['access_token'],
                'expires_at': datetime.now().isoformat()
            })
        
        return result['access_token']
    
    def _map_priority(self, priority):
        """Map local priority to Zoho priority"""
        mapping = {
            'low': 'None',
            'medium': 'Normal',
            'high': 'High',
            'critical': 'Urgent'
        }
        return mapping.get(priority.lower(), 'Normal')
    
    def _map_zoho_status(self, zoho_status):
        """Map Zoho status to local status"""
        mapping = {
            'open': 'pending',
            'in_progress': 'in_progress',
            'completed': 'completed',
            'closed': 'completed'
        }
        return mapping.get(zoho_status.lower(), 'pending')
    
    def _get_project_from_task(self, task_id, access_token):
        """Get project ID for a task (caches for performance)"""
        if task_id in self.projects_cache:
            return self.projects_cache[task_id]
        
        # In production, this would be stored in the database
        return None

zoho_projects_sync = ZohoProjectsSync()

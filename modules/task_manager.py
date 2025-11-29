from datetime import datetime, timedelta
from flask import current_app

class TaskManager:
    def __init__(self):
        pass
    
    def _get_db(self):
        from models import db
        return db
    
    def _get_task_model(self):
        from models import Task
        return Task
    
    def create_task(self, title, assignee, deadline=None, description=None, priority='medium', created_by='user'):
        db = self._get_db()
        Task = self._get_task_model()
        
        deadline_dt = None
        if deadline and isinstance(deadline, str):
            try:
                deadline_dt = datetime.fromisoformat(deadline)
            except ValueError:
                deadline_dt = None
        
        task = Task()
        task.title = title
        task.description = description
        task.assignee = assignee
        task.status = 'pending'
        task.priority = priority
        task.deadline = deadline_dt
        task.created_by = created_by
        
        db.session.add(task)
        db.session.commit()
        
        return {
            'task_id': task.id,
            'title': title,
            'assignee': assignee,
            'status': 'pending',
            'deadline': deadline,
            'message': f'✅ Task created: "{title}" assigned to {assignee}'
        }
    
    def get_tasks(self, user_id='all', status='all'):
        Task = self._get_task_model()
        
        query = Task.query
        
        if user_id != 'all':
            query = query.filter(Task.assignee == user_id)
        
        if status != 'all':
            query = query.filter(Task.status == status)
        
        tasks = query.order_by(Task.created_at.desc()).all()
        
        return [task.to_dict() for task in tasks]
    
    def update_task_status(self, task_id, status):
        db = self._get_db()
        Task = self._get_task_model()
        
        valid_statuses = ['pending', 'in_progress', 'completed', 'cancelled']
        
        if status not in valid_statuses:
            return {'error': f'Invalid status. Use one of: {", ".join(valid_statuses)}'}
        
        task = Task.query.get(task_id)
        if task:
            task.status = status
            task.updated_at = datetime.utcnow()
            db.session.commit()
            return {'message': f'Task {task_id} status updated to {status}'}
        
        return {'error': f'Task {task_id} not found'}
    
    def get_overdue_tasks(self):
        Task = self._get_task_model()
        
        now = datetime.utcnow()
        
        tasks = Task.query.filter(
            Task.deadline.isnot(None),
            Task.deadline < now,
            Task.status.notin_(['completed', 'cancelled'])
        ).order_by(Task.deadline.asc()).all()
        
        overdue = []
        for task in tasks:
            overdue.append({
                'id': task.id,
                'title': task.title,
                'assignee': task.assignee,
                'deadline': task.deadline.isoformat() if task.deadline else None,
                'days_overdue': self._calculate_days_overdue(task.deadline)
            })
        
        return overdue
    
    def get_upcoming_deadlines(self, days=7):
        Task = self._get_task_model()
        
        now = datetime.utcnow()
        future = now + timedelta(days=days)
        
        tasks = Task.query.filter(
            Task.deadline.isnot(None),
            Task.deadline > now,
            Task.deadline <= future,
            Task.status.notin_(['completed', 'cancelled'])
        ).order_by(Task.deadline.asc()).all()
        
        upcoming = []
        for task in tasks:
            upcoming.append({
                'id': task.id,
                'title': task.title,
                'assignee': task.assignee,
                'deadline': task.deadline.isoformat() if task.deadline else None
            })
        
        return upcoming
    
    def _calculate_days_overdue(self, deadline):
        if not deadline:
            return 0
        try:
            now = datetime.utcnow()
            delta = now - deadline
            return delta.days
        except:
            return 0

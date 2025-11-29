import re
from datetime import datetime, timedelta

class BotCommandParser:
    def __init__(self, task_manager, knowledge_base):
        self.task_manager = task_manager
        self.knowledge_base = knowledge_base
    
    def parse_and_execute(self, command_text, user_id):
        command_lower = command_text.lower().strip()
        
        if not command_text:
            return self._help_message()
        
        if 'help' in command_lower:
            return self._help_message()
        
        if command_lower.startswith('create task') or command_lower.startswith('add task'):
            return self._create_task(command_text, user_id)
        
        if command_lower.startswith('my tasks') or command_lower.startswith('list tasks'):
            return self._list_tasks(user_id, command_lower)
        
        if command_lower.startswith('complete task') or command_lower.startswith('finish task'):
            return self._complete_task(command_text)
        
        if command_lower.startswith('search') or command_lower.startswith('find'):
            return self._search_knowledge(command_text)
        
        if command_lower.startswith('mood') or command_lower.startswith('team mood'):
            return self._team_mood()
        
        if command_lower.startswith('overdue'):
            return self._overdue_tasks()
        
        return self._natural_language_fallback(command_text, user_id)
    
    def _help_message(self):
        return {
            'type': 'help',
            'message': '''🤖 **UIWA Bot Commands**

**Task Management:**
• `create task [task description] for [assignee]` - Create a new task
• `my tasks` - List your tasks
• `complete task [task_id]` - Mark task as complete
• `overdue` - Show overdue tasks

**Knowledge Base:**
• `search [query]` - Search the knowledge base
• `find [topic]` - Find information on a topic

**Team Analytics:**
• `mood` or `team mood` - Show team sentiment analysis

**General:**
• `help` - Show this help message

**Examples:**
• `@UIWA create task Deploy new feature for John`
• `@UIWA my tasks`
• `@UIWA search API documentation`
• `@UIWA team mood`
'''
        }
    
    def _create_task(self, command_text, user_id):
        patterns = [
            r'create task\s+(.+?)\s+for\s+(\w+)',
            r'add task\s+(.+?)\s+for\s+(\w+)',
            r'create task\s+(.+)',
        ]
        
        task_title = None
        assignee = user_id
        
        for pattern in patterns:
            match = re.search(pattern, command_text, re.IGNORECASE)
            if match:
                if len(match.groups()) == 2:
                    task_title = match.group(1).strip()
                    assignee = match.group(2).strip()
                else:
                    task_title = match.group(1).strip()
                break
        
        if not task_title:
            return {
                'type': 'error',
                'message': '❌ Could not parse task. Use: `create task [description] for [assignee]`'
            }
        
        deadline = self._extract_deadline(task_title)
        
        result = self.task_manager.create_task(
            title=task_title,
            assignee=assignee,
            deadline=deadline,
            created_by=user_id
        )
        
        return {
            'type': 'task_created',
            'data': result,
            'message': result['message']
        }
    
    def _extract_deadline(self, text):
        text_lower = text.lower()
        
        if 'tomorrow' in text_lower:
            return (datetime.now() + timedelta(days=1)).isoformat()
        
        if 'next week' in text_lower:
            return (datetime.now() + timedelta(weeks=1)).isoformat()
        
        if 'today' in text_lower:
            return datetime.now().isoformat()
        
        return None
    
    def _list_tasks(self, user_id, command_lower):
        if 'all' in command_lower:
            tasks = self.task_manager.get_tasks('all', 'all')
        elif 'pending' in command_lower:
            tasks = self.task_manager.get_tasks(user_id, 'pending')
        elif 'completed' in command_lower:
            tasks = self.task_manager.get_tasks(user_id, 'completed')
        else:
            tasks = self.task_manager.get_tasks(user_id, 'all')
        
        if not tasks:
            return {
                'type': 'tasks_list',
                'data': [],
                'message': '📋 No tasks found.'
            }
        
        message = f'📋 **Your Tasks ({len(tasks)} total):**\n\n'
        
        for task in tasks[:10]:
            status_icon = '✅' if task['status'] == 'completed' else '⏳' if task['status'] == 'in_progress' else '📌'
            message += f"{status_icon} **[{task['id']}]** {task['title']}\n"
            message += f"   Status: {task['status']} | Priority: {task['priority']}\n"
            if task['deadline']:
                message += f"   Deadline: {task['deadline']}\n"
            message += '\n'
        
        return {
            'type': 'tasks_list',
            'data': tasks,
            'message': message
        }
    
    def _complete_task(self, command_text):
        match = re.search(r'(\d+)', command_text)
        
        if not match:
            return {
                'type': 'error',
                'message': '❌ Please specify a task ID. Example: `complete task 5`'
            }
        
        task_id = int(match.group(1))
        result = self.task_manager.update_task_status(task_id, 'completed')
        
        return {
            'type': 'task_updated',
            'data': result,
            'message': f"✅ {result.get('message', 'Task updated')}"
        }
    
    def _search_knowledge(self, command_text):
        match = re.search(r'(?:search|find)\s+(.+)', command_text, re.IGNORECASE)
        
        if not match:
            return {
                'type': 'error',
                'message': '❌ Please specify what to search. Example: `search deployment process`'
            }
        
        query = match.group(1).strip()
        results = self.knowledge_base.search(query)
        
        if not results:
            return {
                'type': 'knowledge_search',
                'data': [],
                'message': f'🔍 No knowledge base entries found for "{query}"'
            }
        
        message = f'🔍 **Knowledge Base Results for "{query}":**\n\n'
        
        for i, result in enumerate(results[:5], 1):
            message += f"**{i}. {result['category'].title()}**\n"
            message += f"{result['content'][:200]}...\n"
            message += f"_Keywords: {', '.join(result['keywords']) if result['keywords'] else 'N/A'}_\n\n"
        
        return {
            'type': 'knowledge_search',
            'data': results,
            'message': message
        }
    
    def _team_mood(self):
        from modules.sentiment_analyzer import SentimentAnalyzer
        analyzer = SentimentAnalyzer()
        
        mood_data = analyzer.get_team_mood('all', 'week')
        
        message = f'''📊 **Team Mood Report (Past Week)**

**Overall Mood Score:** {mood_data['mood_score']}
**Health Status:** {mood_data['health_status'].upper()}
**Total Messages Analyzed:** {mood_data['total_messages']}

**Emotion Breakdown:**
'''
        
        for emotion, data in mood_data['emotion_breakdown'].items():
            message += f"• {emotion.capitalize()}: {data['percentage']}% ({data['count']} messages)\n"
        
        return {
            'type': 'mood_report',
            'data': mood_data,
            'message': message
        }
    
    def _overdue_tasks(self):
        overdue = self.task_manager.get_overdue_tasks()
        
        if not overdue:
            return {
                'type': 'overdue_tasks',
                'data': [],
                'message': '✅ No overdue tasks! Great work!'
            }
        
        message = f'⚠️ **Overdue Tasks ({len(overdue)} total):**\n\n'
        
        for task in overdue:
            message += f"• **[{task['id']}]** {task['title']}\n"
            message += f"  Assignee: {task['assignee']} | {task['days_overdue']} days overdue\n\n"
        
        return {
            'type': 'overdue_tasks',
            'data': overdue,
            'message': message
        }
    
    def _natural_language_fallback(self, command_text, user_id):
        if any(word in command_text.lower() for word in ['task', 'todo', 'do']):
            return self._create_task(f"create task {command_text}", user_id)
        
        return {
            'type': 'unknown',
            'message': f'🤔 I\'m not sure what you mean by "{command_text}". Type `help` for available commands.'
        }

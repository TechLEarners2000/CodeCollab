from modules.zoho_cliq import zoho_cliq
from modules.nlp_parser import nlp_parser
from modules.card_templates import card_templates

class CliQCommands:
    def __init__(self):
        self.commands = {
            '/task': self.handle_task_command,
            '/summary': self.handle_summary_command,
            '/mood': self.handle_mood_command,
            '/knowledge': self.handle_knowledge_command,
            '/help': self.handle_help_command,
        }
    
    def handle_slash_command(self, command, args, user_id, channel_id, deps=None, access_token=None):
        """Route slash commands to handlers"""
        if deps is None:
            deps = {}
        
        handler = self.commands.get(command)
        
        if handler:
            return handler(args, user_id, channel_id, **deps, access_token=access_token)
        else:
            return {
                'type': 'error',
                'message': f'Unknown command: {command}',
                'fallback': True
            }
    
    def handle_task_command(self, args, user_id, channel_id, task_manager, access_token=None):
        """Handle /task command"""
        if not args or args.lower() == 'list':
            tasks = task_manager.get_tasks(user_id=user_id)
            if tasks:
                card = card_templates.task_card(tasks[0]) if tasks else None
            else:
                card = card_templates.error_card("No tasks found")
            return {'card': card, 'tasks': tasks}
        
        # Parse task creation
        parsed = nlp_parser.parse(f"create task {args}")
        
        if 'title' not in parsed['entities']:
            return {
                'type': 'error',
                'message': 'Please provide a task title. Usage: /task Buy groceries for today'
            }
        
        result = task_manager.create_task(
            title=parsed['entities'].get('title', 'New Task'),
            assignee=parsed['entities'].get('assignee', user_id),
            deadline=parsed['entities'].get('deadline'),
            priority=parsed['entities'].get('priority', 'medium'),
            description=parsed.get('raw_text')
        )
        
        card = zoho_cliq.create_task_card({
            'title': result.get('title'),
            'assignee': result.get('assignee'),
            'status': 'pending',
            'priority': parsed['entities'].get('priority', 'Medium'),
            'deadline': parsed['entities'].get('deadline', 'Not set'),
            'id': result.get('task_id')
        })
        
        return {
            'message': result.get('message'),
            'card': card,
            'task_id': result.get('task_id')
        }
    
    def handle_summary_command(self, args, user_id, channel_id, meeting_summarizer=None, access_token=None):
        """Handle /summary command"""
        if not args:
            return {
                'type': 'error',
                'message': 'Please provide text to summarize. Usage: /summary <text>'
            }
        
        if not meeting_summarizer:
            return {'type': 'error', 'message': 'Summarizer not available'}
        
        summary = meeting_summarizer.generate_summary(args, summary_type='bullet')
        
        card = card_templates.summary_card(summary)
        return {'card': card, 'summary': summary}
    
    def handle_mood_command(self, args, user_id, channel_id, sentiment_analyzer=None, access_token=None):
        """Handle /mood command"""
        timeframe = args.lower() if args else 'week'
        
        if timeframe not in ['day', 'week', 'month']:
            timeframe = 'week'
        
        if not sentiment_analyzer:
            return {'type': 'error', 'message': 'Sentiment analyzer not available'}
        
        mood_data = sentiment_analyzer.get_team_mood(channel_id, timeframe)
        
        card = card_templates.mood_card(mood_data)
        return {'card': card, 'mood': mood_data}
    
    def handle_knowledge_command(self, args, user_id, channel_id, knowledge_base=None, access_token=None):
        """Handle /knowledge command"""
        if not args:
            return {
                'type': 'error',
                'message': 'Please provide a search query. Usage: /knowledge <query>'
            }
        
        if not knowledge_base:
            return {'type': 'error', 'message': 'Knowledge base not available'}
        
        results = knowledge_base.search(args)
        
        card = card_templates.knowledge_card(results, args)
        return {'card': card, 'results': results}
    
    def handle_help_command(self, args, user_id, channel_id, access_token=None):
        """Handle /help command"""
        help_text = """
**UIWA Bot Commands:**

📋 **/task [description]** - Create or list tasks
   Examples:
   - `/task` - List your tasks
   - `/task Buy groceries for tomorrow`
   - `/task Call John by 5pm`

📝 **/summary <text>** - Summarize text or meeting notes
   Example: `/summary Meeting discussed Q4 roadmap, decided on timeline`

😊 **/mood [day|week|month]** - Get team sentiment
   Example: `/mood week`

🔍 **/knowledge <query>** - Search knowledge base
   Example: `/knowledge how to deploy`

❓ **/help** - Show this help message

**Natural Language:**
- @UIWA create task "Buy coffee" for tomorrow
- @UIWA what's the team mood?
- @UIWA find docs about deployment
        """
        
        return {
            'type': 'info',
            'message': help_text
        }
    
    def _create_task_list_card(self, tasks):
        """Create interactive task list card"""
        sections = []
        
        if not tasks:
            sections.append({
                'id': 'empty',
                'elements': [{'type': 'text', 'text': '✅ No tasks!'}]
            })
        else:
            for task in tasks[:5]:
                status_emoji = '✅' if task.get('status') == 'completed' else '⏳'
                task_text = f"{status_emoji} {task.get('title', 'Untitled')}\n"
                task_text += f"   Assignee: {task.get('assignee', 'Unassigned')}\n"
                if task.get('deadline'):
                    task_text += f"   Deadline: {task.get('deadline')}"
                
                sections.append({
                    'id': f"task_{task.get('id')}",
                    'elements': [{'type': 'text', 'text': task_text}]
                })
        
        return {
            'title': '📋 Your Tasks',
            'theme': 'modern-inline',
            'sections': sections
        }
    
    def _create_summary_card(self, summary):
        """Create summary display card"""
        bullets = summary.get('bullet_summary', [])
        bullets_text = '\n'.join([f"• {b}" for b in bullets[:5]])
        
        return {
            'title': '📝 Summary',
            'theme': 'modern-inline',
            'sections': [
                {
                    'id': 'summary',
                    'elements': [
                        {'type': 'text', 'text': bullets_text}
                    ]
                }
            ]
        }
    
    def _create_mood_card(self, mood_data):
        """Create mood analytics card"""
        mood_score = mood_data.get('mood_score', 0)
        health = mood_data.get('health_status', 'unknown')
        
        mood_emoji = '😊' if mood_score > 0.6 else '😐' if mood_score > 0.3 else '😟'
        
        return {
            'title': f'{mood_emoji} Team Sentiment',
            'theme': 'modern-inline',
            'sections': [
                {
                    'id': 'mood',
                    'elements': [
                        {'type': 'text', 'text': f"Score: {mood_score:.1%}\nHealth: {health}"}
                    ]
                }
            ]
        }
    
    def _create_knowledge_card(self, results, query):
        """Create knowledge search results card"""
        if not results:
            elements = [{'type': 'text', 'text': f"No results found for '{query}'"}]
        else:
            elements = [{'type': 'text', 'text': f"Found {len(results)} results:\n"}]
            for result in results[:3]:
                elements.append({
                    'type': 'text',
                    'text': f"• {result.get('content', '')[:100]}..."
                })
        
        return {
            'title': '🔍 Knowledge Results',
            'theme': 'modern-inline',
            'sections': [
                {'id': 'results', 'elements': elements}
            ]
        }

cliq_commands = CliQCommands()

"""Zoho Cliq Card Template Builder"""

class CardTemplates:
    @staticmethod
    def task_card(task_data):
        """Build interactive task card"""
        deadline_text = ""
        if task_data.get('deadline'):
            deadline_text = f"\n⏰ **Deadline:** {task_data['deadline']}"
        
        return {
            'title': f"📋 {task_data.get('title', 'Task')}",
            'theme': 'modern-inline',
            'sections': [
                {
                    'id': 'task_details',
                    'elements': [
                        {
                            'type': 'text',
                            'text': f"""👤 **Assigned to:** {task_data.get('assignee', 'Unassigned')}
📊 **Status:** {task_data.get('status', 'pending')}
🎯 **Priority:** {task_data.get('priority', 'Medium')}{deadline_text}
📝 **Description:** {task_data.get('description', 'No description')}"""
                        }
                    ]
                }
            ],
            'buttons': [
                {
                    'label': '✅ Complete',
                    'action': {
                        'type': 'invoke.function',
                        'data': {'action': 'complete', 'task_id': task_data.get('id')}
                    }
                },
                {
                    'label': '✏️ Edit',
                    'action': {
                        'type': 'invoke.function',
                        'data': {'action': 'edit', 'task_id': task_data.get('id')}
                    }
                }
            ]
        }
    
    @staticmethod
    def summary_card(summary_data):
        """Build meeting summary card"""
        bullets = summary_data.get('bullet_summary', [])
        decisions = summary_data.get('key_decisions', [])
        actions = summary_data.get('action_items', [])
        
        elements = []
        
        if bullets:
            elements.append({
                'type': 'text',
                'text': '**Key Points:**\n' + '\n'.join([f"• {b}" for b in bullets[:5]])
            })
        
        if decisions:
            elements.append({
                'type': 'text',
                'text': '\n**Decisions Made:**\n' + '\n'.join([f"✓ {d}" for d in decisions[:5]])
            })
        
        if actions:
            action_text = '\n**Action Items:**\n'
            for action in actions[:5]:
                if isinstance(action, dict):
                    action_text += f"→ {action.get('task', 'Task')} ({action.get('assignee', 'TBD')})\n"
                else:
                    action_text += f"→ {action}\n"
            elements.append({'type': 'text', 'text': action_text})
        
        return {
            'title': '📝 Meeting Summary',
            'theme': 'modern-inline',
            'sections': [{'id': 'summary', 'elements': elements}]
        }
    
    @staticmethod
    def mood_card(mood_data):
        """Build team mood analytics card"""
        mood_score = mood_data.get('mood_score', 0)
        health_status = mood_data.get('health_status', 'unknown')
        emotion_breakdown = mood_data.get('emotion_breakdown', {})
        
        # Emoji based on mood score
        if mood_score >= 0.7:
            emoji = '😊'
            status = 'Excellent'
        elif mood_score >= 0.5:
            emoji = '😐'
            status = 'Good'
        elif mood_score >= 0.3:
            emoji = '😕'
            status = 'Fair'
        else:
            emoji = '😟'
            status = 'Needs Attention'
        
        breakdown_text = ""
        if emotion_breakdown:
            breakdown_text = "\n**Emotion Breakdown:**\n"
            for emotion, count in emotion_breakdown.items():
                breakdown_text += f"• {emotion}: {count}\n"
        
        return {
            'title': f'{emoji} Team Sentiment',
            'theme': 'modern-inline',
            'sections': [
                {
                    'id': 'mood_data',
                    'elements': [
                        {
                            'type': 'text',
                            'text': f"""📊 **Mood Score:** {mood_score:.0%}
💚 **Health Status:** {status}
🎯 **Timeframe:** {mood_data.get('timeframe', 'week')}{breakdown_text}"""
                        }
                    ]
                }
            ]
        }
    
    @staticmethod
    def knowledge_card(results, query):
        """Build knowledge search results card"""
        if not results:
            elements = [{
                'type': 'text',
                'text': f"🔍 No results found for '{query}'"
            }]
        else:
            elements = [{
                'type': 'text',
                'text': f"🔍 Found {len(results)} knowledge items"
            }]
            
            for result in results[:5]:
                content = result.get('content', '')
                if len(content) > 150:
                    content = content[:150] + "..."
                
                category = result.get('category', 'general')
                elements.append({
                    'type': 'text',
                    'text': f"\n**[{category.upper()}]** {content}"
                })
        
        return {
            'title': '📚 Knowledge Results',
            'theme': 'modern-inline',
            'sections': [{'id': 'results', 'elements': elements}]
        }
    
    @staticmethod
    def error_card(error_message):
        """Build error notification card"""
        return {
            'title': '⚠️ Error',
            'theme': 'modern-inline',
            'sections': [
                {
                    'id': 'error',
                    'elements': [
                        {'type': 'text', 'text': f"❌ {error_message}"}
                    ]
                }
            ]
        }

card_templates = CardTemplates()

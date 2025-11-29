import re
from datetime import datetime, timedelta

class NLPParser:
    def __init__(self):
        self.intents = {
            'create_task': ['create task', 'add task', 'new task', 'make task'],
            'list_tasks': ['list tasks', 'show tasks', 'my tasks', 'get tasks'],
            'complete_task': ['complete task', 'finish task', 'mark done', 'done with'],
            'summarize': ['summarize', 'summary', 'recap', 'sum up'],
            'transcribe': ['transcribe', 'transcription', 'audio', 'convert audio'],
            'mood': ['mood', 'sentiment', 'team mood', 'how is team'],
            'knowledge': ['search', 'find', 'knowledge', 'look up'],
            'schedule_meeting': ['schedule meeting', 'meeting at', 'book meeting']
        }
    
    def parse(self, text):
        """Parse command text and extract intent + entities"""
        text_lower = text.lower().strip()
        
        result = {
            'intent': None,
            'entities': {},
            'confidence': 0.0,
            'raw_text': text
        }
        
        # Detect intent
        for intent, keywords in self.intents.items():
            for keyword in keywords:
                if keyword in text_lower:
                    result['intent'] = intent
                    result['confidence'] = 0.8
                    break
            if result['intent']:
                break
        
        if not result['intent']:
            result['intent'] = 'unknown'
            result['confidence'] = 0.0
            return result
        
        # Extract entities based on intent
        result['entities'] = self._extract_entities(text_lower, result['intent'])
        
        return result
    
    def _extract_entities(self, text, intent):
        """Extract entities from text based on intent"""
        entities = {}
        
        # Extract person names (email-like or capitalized)
        email_match = re.search(r'\b([a-zA-Z]+(?:\s+[a-zA-Z]+)?)\s*(?:@|<|email)', text)
        if email_match:
            entities['assignee'] = email_match.group(1).strip()
        else:
            names = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b', text)
            if names:
                entities['assignee'] = names[-1] if names else None
        
        # Extract dates with more patterns
        date_patterns = {
            r'today': datetime.now(),
            r'tomorrow': datetime.now() + timedelta(days=1),
            r'next\s+week': datetime.now() + timedelta(days=7),
            r'next\s+monday': self._next_weekday(0),
            r'next\s+tuesday': self._next_weekday(1),
            r'next\s+wednesday': self._next_weekday(2),
            r'next\s+thursday': self._next_weekday(3),
            r'next\s+friday': self._next_weekday(4),
            r'in\s+(\d+)\s+days': None,  # Handled separately
            r'(\d{1,2})/(\d{1,2})/(\d{4})': None,  # MM/DD/YYYY
        }
        
        for date_pattern, date_obj in date_patterns.items():
            if date_pattern.startswith(r'in\s+'):
                match = re.search(date_pattern, text)
                if match:
                    days = int(match.group(1))
                    entities['deadline'] = (datetime.now() + timedelta(days=days)).isoformat()
                    break
            elif date_pattern.startswith(r'(\d'):
                match = re.search(date_pattern, text)
                if match:
                    try:
                        month, day, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
                        entities['deadline'] = datetime(year, month, day).isoformat()
                        break
                    except (ValueError, IndexError):
                        pass
            else:
                if re.search(date_pattern, text):
                    entities['deadline'] = date_obj.isoformat()
                    break
        
        # Extract time with various formats
        time_match = re.search(r'\b(\d{1,2}):(\d{2})\s*(am|pm)?\b', text, re.IGNORECASE)
        if time_match:
            hour = time_match.group(1)
            minute = time_match.group(2)
            period = time_match.group(3)
            
            if period and period.lower() == 'pm' and int(hour) != 12:
                hour = str(int(hour) + 12)
            elif period and period.lower() == 'am' and int(hour) == 12:
                hour = '0'
            
            entities['time'] = f"{hour}:{minute}"
        
        # Extract priority with more keywords
        priorities = {
            r'urgent|critical|asap|immediately': 'high',
            r'high.*priority|important': 'high',
            r'normal|medium|standard': 'medium',
            r'low.*priority|whenever|low': 'low'
        }
        
        for priority_pattern, priority_value in priorities.items():
            if re.search(priority_pattern, text):
                entities['priority'] = priority_value
                break
        
        # Extract task title (words between "create/add" and deadline/person)
        task_patterns = [
            r'(?:create|add|make) task (?:to |for )?(.+?)(?:for|to|on|at|by)?',
            r'task[:\s]+(.+?)(?:for|to|on|at|by)?'
        ]
        
        for pattern in task_patterns:
            match = re.search(pattern, text)
            if match:
                task_title = match.group(1).strip()
                # Clean up common endings
                task_title = re.sub(r'\s+(for|to|on|at|by)\s+.*', '', task_title)
                if task_title and len(task_title) > 2:
                    entities['title'] = task_title
                    break
        
        # Extract query for search/knowledge
        search_patterns = [
            r'(?:search|find|look up|knowledge) (?:for |about )?(.+)',
        ]
        
        for pattern in search_patterns:
            match = re.search(pattern, text)
            if match:
                entities['query'] = match.group(1).strip()
                break
        
        # Extract meeting participants
        if 'meeting' in text or 'schedule' in text:
            # Look for "with [person]" pattern
            with_match = re.search(r'with\s+(.+?)(?:at|on)?', text)
            if with_match:
                entities['participants'] = [with_match.group(1).strip()]
        
        return entities
    
    def _next_weekday(self, weekday):
        """Get next occurrence of weekday (0=Monday, 6=Sunday)"""
        today = datetime.now()
        days_ahead = weekday - today.weekday()
        if days_ahead <= 0:
            days_ahead += 7
        return today + timedelta(days=days_ahead)

nlp_parser = NLPParser()

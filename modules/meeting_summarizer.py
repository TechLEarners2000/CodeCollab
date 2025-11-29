import os
from openai import OpenAI
from datetime import datetime
import json

class MeetingSummarizer:
    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY')
        self.client = OpenAI(api_key=api_key) if api_key else None
    
    def _get_db(self):
        from models import db
        return db
    
    def _get_meeting_model(self):
        from models import MeetingSummary
        return MeetingSummary
    
    def generate_summary(self, meeting_notes, title="Meeting", summary_type="bullet"):
        if not self.client:
            return self._fallback_summary(meeting_notes, title, summary_type)
        
        try:
            if summary_type == "bullet":
                prompt = f"""Analyze the following meeting notes and provide:
1. A concise bullet-point summary (3-5 key points)
2. Key decisions made (list each decision)
3. Action items with assignees if mentioned (format: task | assignee | deadline if available)

Meeting: {title}
Notes:
{meeting_notes}

Return the response as JSON with keys: bullet_summary (array), key_decisions (array), action_items (array of objects with task, assignee, deadline)"""
            
            elif summary_type == "paragraph":
                prompt = f"""Summarize the following meeting notes in 2-3 concise paragraphs highlighting the main topics, decisions, and outcomes.

Meeting: {title}
Notes:
{meeting_notes}"""
            
            else:
                prompt = f"""Extract action items from the following meeting notes. For each action item, identify:
- The task to be done
- Who should do it (if mentioned)
- When it should be done (if mentioned)

Meeting: {title}
Notes:
{meeting_notes}

Return as JSON array with objects containing: task, assignee, deadline"""
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert meeting assistant that creates clear, actionable summaries."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=800,
                timeout=10
            )
            
            result_text = response.choices[0].message.content.strip()
            
            try:
                if summary_type in ["bullet", "action_items"]:
                    result = json.loads(result_text)
                else:
                    result = {'summary': result_text}
            except json.JSONDecodeError:
                if summary_type == "bullet":
                    lines = result_text.split('\n')
                    result = {
                        'bullet_summary': [line.strip('- ').strip() for line in lines if line.strip()],
                        'key_decisions': [],
                        'action_items': []
                    }
                else:
                    result = {'summary': result_text}
            
            self._save_summary(title, meeting_notes, result)
            
            return result
        
        except Exception as e:
            print(f"OpenAI API error in meeting summarizer: {e}")
            return self._fallback_summary(meeting_notes, title, summary_type)
    
    def _fallback_summary(self, meeting_notes, title, summary_type):
        try:
            lines = meeting_notes.split('\n')
            cleaned_lines = [l.strip() for l in lines if l.strip()]
            
            if summary_type == "bullet":
                result = {
                    'bullet_summary': cleaned_lines[:5] if cleaned_lines else ['No summary available'],
                    'key_decisions': [],
                    'action_items': []
                }
            elif summary_type == "paragraph":
                result = {'summary': ' '.join(cleaned_lines[:3])}
            else:
                result = {'action_items': []}
            
            self._save_summary(title, meeting_notes, result)
            return result
        except Exception as e:
            print(f"Fallback summary generation failed: {e}")
            return {'bullet_summary': ['Error generating summary'], 'key_decisions': [], 'action_items': []}
    
    def _save_summary(self, title, original_notes, summary_data):
        try:
            db = self._get_db()
            MeetingSummary = self._get_meeting_model()
            
            summary = MeetingSummary(
                title=title,
                original_notes=original_notes,
                bullet_summary=json.dumps(summary_data.get('bullet_summary', [])),
                key_decisions=json.dumps(summary_data.get('key_decisions', [])),
                action_items=json.dumps(summary_data.get('action_items', []))
            )
            
            db.session.add(summary)
            db.session.commit()
        except Exception as e:
            print(f"Error saving summary: {e}")

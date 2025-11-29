import os
from openai import OpenAI
from datetime import datetime
from sqlalchemy import or_
import json
import re

class KnowledgeBase:
    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY')
        self.client = OpenAI(api_key=api_key) if api_key else None
        
        self.knowledge_triggers = [
            r'how to',
            r'what is',
            r'where is',
            r'when to',
            r'why',
            r'process for',
            r'steps to',
            r'guide',
            r'documentation',
            r'procedure'
        ]
    
    def _get_db(self):
        from models import db
        return db
    
    def _get_kb_model(self):
        from models import KnowledgeEntry
        return KnowledgeEntry
    
    def extract_and_store(self, message, user_id, channel_id):
        if not self._is_knowledge_worthy(message):
            return None
        
        if self.client:
            try:
                extraction = self._extract_with_ai(message)
                if extraction and extraction.get('is_knowledge'):
                    self._store_knowledge(
                        content=extraction.get('content', message),
                        category=extraction.get('category', 'general'),
                        keywords=extraction.get('keywords', []),
                        user_id=user_id,
                        channel_id=channel_id
                    )
                    return extraction
            except:
                pass
        
        keywords = self._extract_keywords_simple(message)
        if keywords:
            self._store_knowledge(
                content=message,
                category='general',
                keywords=keywords,
                user_id=user_id,
                channel_id=channel_id
            )
        
        return None
    
    def _is_knowledge_worthy(self, message):
        if len(message) < 30:
            return False
        
        message_lower = message.lower()
        
        for trigger in self.knowledge_triggers:
            if re.search(trigger, message_lower):
                return True
        
        return False
    
    def _extract_with_ai(self, message):
        try:
            if not self.client:
                return None
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a knowledge extraction expert. Determine if a message contains reusable knowledge. Return JSON with: is_knowledge (boolean), content (cleaned summary), category (technical/process/policy/general), keywords (array of 3-5 key terms)."},
                    {"role": "user", "content": f"Analyze this message: {message}"}
                ],
                temperature=0.3,
                max_tokens=200,
                timeout=5
            )
            
            result_text = response.choices[0].message.content
            if result_text:
                result_text = result_text.strip()
            
            try:
                if result_text:
                    result = json.loads(result_text)
                    return result
            except json.JSONDecodeError:
                pass
            return None
        
        except Exception as e:
            print(f"OpenAI API error in knowledge extraction: {e}")
            return None
    
    def _extract_keywords_simple(self, message):
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'}
        
        words = re.findall(r'\b[a-zA-Z]{4,}\b', message.lower())
        
        keywords = [word for word in words if word not in common_words]
        
        return list(set(keywords[:5]))
    
    def _store_knowledge(self, content, category, keywords, user_id, channel_id):
        try:
            db = self._get_db()
            KnowledgeEntry = self._get_kb_model()
            
            keywords_str = json.dumps(keywords) if isinstance(keywords, list) else keywords
            
            entry = KnowledgeEntry()
            entry.content = content
            entry.category = category
            entry.keywords = keywords_str
            entry.user_id = user_id
            entry.channel_id = channel_id
            
            db.session.add(entry)
            db.session.commit()
        except Exception as e:
            print(f"Error storing knowledge: {e}")
    
    def search(self, query):
        KnowledgeEntry = self._get_kb_model()
        
        query_lower = query.lower()
        search_pattern = f'%{query_lower}%'
        
        results = KnowledgeEntry.query.filter(
            or_(
                KnowledgeEntry.content.ilike(search_pattern),
                KnowledgeEntry.keywords.ilike(search_pattern)
            )
        ).order_by(KnowledgeEntry.created_at.desc()).limit(10).all()
        
        output = []
        for entry in results:
            try:
                keywords = json.loads(entry.keywords) if entry.keywords else []
            except:
                keywords = []
            
            output.append({
                'id': entry.id,
                'content': entry.content,
                'category': entry.category,
                'keywords': keywords,
                'created_at': entry.created_at.isoformat() if entry.created_at else None
            })
        
        if self.client and len(output) > 0:
            try:
                output = self._rank_with_ai(query, output)
            except:
                pass
        
        return output
    
    def _rank_with_ai(self, query, results):
        return results[:5]

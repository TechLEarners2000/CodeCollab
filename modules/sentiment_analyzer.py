import os
from openai import OpenAI
from datetime import datetime, timedelta
from sqlalchemy import func
import json

class SentimentAnalyzer:
    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY')
        self.client = OpenAI(api_key=api_key) if api_key else None
        
        self.emotion_keywords = {
            'angry': ['angry', 'furious', 'mad', 'upset', 'irritated', 'frustrated'],
            'stressed': ['stressed', 'overwhelmed', 'pressure', 'anxious', 'worried'],
            'confused': ['confused', 'unclear', 'don\'t understand', 'lost', 'puzzled'],
            'sad': ['sad', 'disappointed', 'down', 'unhappy', 'depressed'],
            'urgent': ['urgent', 'asap', 'immediately', 'critical', 'emergency', 'now'],
            'positive': ['great', 'excellent', 'amazing', 'fantastic', 'wonderful', 'happy']
        }
    
    def _get_db(self):
        from models import db
        return db
    
    def _get_sentiment_model(self):
        from models import SentimentLog
        return SentimentLog
    
    def analyze_message(self, message, user_id='unknown', channel_id='general'):
        if not message:
            return {
                'emotion': 'neutral',
                'score': 0.5,
                'needs_attention': False
            }
        
        message_lower = message.lower()
        
        detected_emotions = []
        for emotion, keywords in self.emotion_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                detected_emotions.append(emotion)
        
        if self.client and len(message) > 20:
            try:
                ai_sentiment = self._analyze_with_ai(message)
                primary_emotion = ai_sentiment.get('emotion', 'neutral')
                score = ai_sentiment.get('score', 0.5)
            except Exception as e:
                print(f"AI sentiment analysis failed, using keyword-based fallback: {e}")
                primary_emotion = detected_emotions[0] if detected_emotions else 'neutral'
                score = 0.7 if detected_emotions else 0.5
        else:
            primary_emotion = detected_emotions[0] if detected_emotions else 'neutral'
            score = 0.7 if detected_emotions else 0.5
        
        needs_attention = primary_emotion in ['angry', 'stressed', 'urgent'] or score > 0.8
        
        try:
            self._log_sentiment(message, user_id, channel_id, primary_emotion, score, needs_attention)
        except Exception as e:
            print(f"Failed to log sentiment: {e}")
        
        return {
            'emotion': primary_emotion,
            'score': score,
            'needs_attention': needs_attention,
            'detected_emotions': detected_emotions
        }
    
    def _analyze_with_ai(self, message):
        try:
            if not self.client:
                return {'emotion': 'neutral', 'score': 0.5}
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a sentiment analysis expert. Analyze the emotion and urgency in messages. Return JSON with 'emotion' (angry/stressed/confused/sad/urgent/positive/neutral) and 'score' (0-1, where 1 is very intense)."},
                    {"role": "user", "content": f"Analyze this message: {message}"}
                ],
                temperature=0.2,
                max_tokens=100,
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
            return {'emotion': 'neutral', 'score': 0.5}
        
        except Exception as e:
            print(f"OpenAI API error in sentiment analysis: {e}")
            return {'emotion': 'neutral', 'score': 0.5}
    
    def _log_sentiment(self, message, user_id, channel_id, emotion, score, needs_attention):
        try:
            db = self._get_db()
            SentimentLog = self._get_sentiment_model()
            
            log = SentimentLog()
            log.message = message[:500]
            log.user_id = user_id
            log.channel_id = channel_id
            log.emotion = emotion
            log.score = score
            log.needs_attention = needs_attention
            
            db.session.add(log)
            db.session.commit()
        except Exception as e:
            print(f"Error logging sentiment: {e}")
    
    def get_team_mood(self, channel_id='all', timeframe='week'):
        SentimentLog = self._get_sentiment_model()
        
        if timeframe == 'day':
            delta = timedelta(days=1)
        elif timeframe == 'week':
            delta = timedelta(weeks=1)
        else:
            delta = timedelta(days=30)
        
        start_date = datetime.utcnow() - delta
        
        query = SentimentLog.query.filter(SentimentLog.created_at >= start_date)
        
        if channel_id != 'all':
            query = query.filter(SentimentLog.channel_id == channel_id)
        
        from models import db
        results = db.session.query(
            SentimentLog.emotion,
            func.count(SentimentLog.id).label('count'),
            func.avg(SentimentLog.score).label('avg_score')
        ).filter(SentimentLog.created_at >= start_date)
        
        if channel_id != 'all':
            results = results.filter(SentimentLog.channel_id == channel_id)
        
        results = results.group_by(SentimentLog.emotion).all()
        
        total_messages = sum(r.count for r in results) if results else 0
        
        emotion_breakdown = {}
        positive_count = 0
        negative_count = 0
        
        for row in results:
            emotion_breakdown[row.emotion] = {
                'count': row.count,
                'percentage': round((row.count / total_messages * 100), 2) if total_messages > 0 else 0,
                'avg_intensity': round(float(row.avg_score), 2) if row.avg_score else 0
            }
            
            if row.emotion == 'positive':
                positive_count = row.count
            elif row.emotion in ['angry', 'sad', 'stressed']:
                negative_count += row.count
        
        if total_messages > 0:
            mood_score = round(((positive_count - negative_count) / total_messages) * 100, 2)
        else:
            mood_score = 0
        
        return {
            'timeframe': timeframe,
            'total_messages': total_messages,
            'mood_score': mood_score,
            'emotion_breakdown': emotion_breakdown,
            'health_status': self._calculate_health_status(mood_score)
        }
    
    def _calculate_health_status(self, mood_score):
        if mood_score >= 50:
            return 'excellent'
        elif mood_score >= 20:
            return 'good'
        elif mood_score >= -20:
            return 'fair'
        else:
            return 'needs_attention'

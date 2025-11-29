from flask import Flask, request, jsonify
from datetime import datetime
import os
import time
import threading
from dotenv import load_dotenv

from models import db, Task, KnowledgeEntry, SentimentLog, MeetingSummary, ZohoToken, UserSettings
from modules.meeting_summarizer import MeetingSummarizer
from modules.task_manager import TaskManager
from modules.sentiment_analyzer import SentimentAnalyzer
from modules.knowledge_base import KnowledgeBase
from modules.bot_commands import BotCommandParser
from modules.zoho_oauth import zoho_oauth
from modules.zoho_cliq import zoho_cliq
from modules.zoho_projects import zoho_projects
from modules.zoho_calendar import zoho_calendar
from modules.zoho_workdrive import zoho_workdrive
from modules.speech_to_text import speech_to_text
from modules.encryption import vault
from modules.cliq_commands import cliq_commands
from modules.zoho_projects_sync import zoho_projects_sync
from modules.error_queue import error_queue
from modules.nlp_parser import nlp_parser
from modules.speaker_diarization import speaker_diarization
from modules.oauth_token_manager import oauth_token_manager
from modules.card_templates import card_templates

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'uiwa-bot-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_recycle': 300,
    'pool_pre_ping': True,
}
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

meeting_summarizer = MeetingSummarizer()
task_manager = TaskManager()
sentiment_analyzer = SentimentAnalyzer()
knowledge_base = KnowledgeBase()
command_parser = BotCommandParser(task_manager, knowledge_base)

# Start background retry processor
def retry_processor():
    """Background worker to retry failed Zoho API calls"""
    while True:
        try:
            zoho_projects_sync.process_retry_queue()
            time.sleep(60)
        except Exception as e:
            print(f"Retry processor error: {e}")
            time.sleep(60)

retry_thread = threading.Thread(target=retry_processor, daemon=True)
retry_thread.start()

@app.route('/', methods=['GET'])
def home():
    integrations = {
        'zoho_oauth': zoho_oauth.is_configured(),
        'zoho_cliq': zoho_cliq.is_configured(),
        'zoho_projects': zoho_projects.is_configured(),
        'zoho_workdrive': zoho_workdrive.is_configured(),
        'speech_to_text': speech_to_text.is_configured(),
        'openai': bool(os.environ.get('OPENAI_API_KEY'))
    }
    
    return jsonify({
        'status': 'online',
        'bot': 'UIWA - Unified Intelligent Workplace Assistant',
        'version': '2.0.0',
        'database': 'PostgreSQL',
        'modules': [
            'Meeting Intelligence',
            'Task Management',
            'Sentiment Analysis',
            'Knowledge Base',
            'Team Mood Tracking',
            'Zoho Cliq Integration',
            'Zoho Projects Integration',
            'Zoho Calendar Integration',
            'Zoho WorkDrive Integration',
            'Speech-to-Text (Whisper)',
            'Token Vault & Encryption'
        ],
        'integrations': integrations
    })

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        data = request.json
        
        if data is None:
            return jsonify({'status': 'error', 'message': 'Invalid JSON payload'}), 400
        
        message_type = data.get('type', 'message')
        
        if message_type == 'message':
            return handle_message(data)
        elif message_type == 'meeting':
            return handle_meeting(data)
        else:
            return jsonify({'status': 'ignored', 'reason': 'unsupported event type'})
    
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

def handle_message(data):
    try:
        message = data.get('message', '')
        user_id = data.get('user_id', 'unknown')
        channel_id = data.get('channel_id', 'general')
        
        sentiment = sentiment_analyzer.analyze_message(message)
        
        if message.startswith('@UIWA') or message.startswith('/uiwa'):
            try:
                command_text = message.replace('@UIWA', '').replace('/uiwa', '').strip()
                response = command_parser.parse_and_execute(command_text, user_id)
            except Exception as e:
                print(f"Command parsing failed: {e}")
                response = {'type': 'error', 'message': 'Command processing failed', 'fallback': True}
            
            return jsonify({
                'status': 'success',
                'response': response,
                'sentiment': sentiment
            })
        
        try:
            knowledge_base.extract_and_store(message, user_id, channel_id)
        except Exception as e:
            print(f"Knowledge extraction failed: {e}")
        
        if sentiment['needs_attention']:
            return jsonify({
                'status': 'success',
                'alert': True,
                'message': f"⚠️ Message flagged for attention: {sentiment['emotion']} tone detected",
                'sentiment': sentiment
            })
        
        return jsonify({
            'status': 'success',
            'sentiment': sentiment
        })
    except Exception as e:
        print(f"Message handling error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

def handle_meeting(data):
    try:
        meeting_notes = data.get('notes', '')
        meeting_title = data.get('title', 'Untitled Meeting')
        participants = data.get('participants', [])
        
        summary = meeting_summarizer.generate_summary(meeting_notes, meeting_title)
        
        if summary.get('action_items'):
            for action in summary['action_items']:
                try:
                    task_manager.create_task(
                        title=action.get('task', 'Untitled Task'),
                        assignee=action.get('assignee', 'unassigned'),
                        deadline=action.get('deadline'),
                        created_by='UIWA_AUTO'
                    )
                except Exception as e:
                    print(f"Failed to create task from meeting action: {e}")
        
        return jsonify({
            'status': 'success',
            'summary': summary
        })
    except Exception as e:
        print(f"Meeting handling error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    try:
        user_id = request.args.get('user_id', 'all')
        status = request.args.get('status', 'all')
        
        tasks = task_manager.get_tasks(user_id, status)
        return jsonify({'tasks': tasks})
    except Exception as e:
        print(f"Task retrieval error: {e}")
        return jsonify({'tasks': [], 'error': 'Failed to retrieve tasks', 'fallback': True}), 200

@app.route('/api/mood', methods=['GET'])
def get_team_mood():
    try:
        channel_id = request.args.get('channel_id', 'all')
        timeframe = request.args.get('timeframe', 'week')
        
        mood_data = sentiment_analyzer.get_team_mood(channel_id, timeframe)
        return jsonify(mood_data)
    except Exception as e:
        print(f"Mood analysis error: {e}")
        return jsonify({'mood_score': 0, 'health_status': 'unknown', 'error': 'Mood calculation failed', 'fallback': True}), 200

@app.route('/api/knowledge', methods=['GET'])
def search_knowledge():
    try:
        query = request.args.get('query', '')
        
        if not query:
            return jsonify({'error': 'Query parameter required'}), 400
        
        results = knowledge_base.search(query)
        return jsonify({'results': results})
    except Exception as e:
        print(f"Knowledge search error: {e}")
        return jsonify({'results': [], 'error': 'Search failed', 'fallback': True}), 200

@app.route('/api/summarize', methods=['POST'])
def summarize_text():
    try:
        data = request.json
        
        if data is None:
            return jsonify({'error': 'Invalid JSON payload'}), 400
        
        text = data.get('text', '')
        summary_type = data.get('type', 'bullet')
        
        if not text:
            return jsonify({'error': 'Text required'}), 400
        
        summary = meeting_summarizer.generate_summary(text, summary_type=summary_type)
        return jsonify(summary)
    except Exception as e:
        print(f"Summarization error: {e}")
        return jsonify({'bullet_summary': ['Error generating summary'], 'error': str(e), 'fallback': True}), 200

@app.route('/zoho/auth', methods=['GET'])
def zoho_auth():
    state = request.args.get('state', 'uiwa-auth')
    result = zoho_oauth.get_authorization_url(state)
    return jsonify(result)

@app.route('/zoho/callback', methods=['GET'])
def zoho_callback():
    code = request.args.get('code')
    state = request.args.get('state')
    error = request.args.get('error')
    
    if error:
        return jsonify({'error': error, 'description': request.args.get('error_description')}), 400
    
    if not code:
        return jsonify({'error': 'Authorization code not provided'}), 400
    
    tokens = zoho_oauth.exchange_code_for_tokens(code)
    
    if 'error' in tokens:
        return jsonify(tokens), 400
    
    user_id = state or 'default_user'
    
    vault.store_token(
        user_id=user_id,
        service='zoho',
        access_token=tokens.get('access_token'),
        refresh_token=tokens.get('refresh_token'),
        expires_in=tokens.get('expires_in', 3600)
    )
    
    return jsonify({
        'status': 'success',
        'message': 'Zoho OAuth authorization successful. Tokens securely stored.',
        'scope': tokens.get('scope'),
        'user_id': user_id
    })

@app.route('/api/transcribe', methods=['POST'])
def transcribe_audio():
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        language = request.form.get('language')
        
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp:
            audio_file.save(tmp.name)
            result = speech_to_text.transcribe_audio(tmp.name, language)
            os.unlink(tmp.name)
        
        return jsonify(result)
    except Exception as e:
        print(f"Transcription error: {e}")
        return jsonify({'text': 'Transcription unavailable', 'error': str(e), 'fallback': True}), 200

@app.route('/api/transcribe/meeting', methods=['POST'])
def transcribe_meeting():
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        detect_speakers = request.form.get('detect_speakers', 'false').lower() == 'true'
        auto_summarize = request.form.get('auto_summarize', 'false').lower() == 'true'
        meeting_title = request.form.get('title', 'Meeting')
        
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp:
            audio_file.save(tmp.name)
            transcription = speech_to_text.transcribe_meeting_audio(tmp.name, detect_speakers)
            os.unlink(tmp.name)
        
        result = {'transcription': transcription}
        
        if auto_summarize and transcription.get('full_text'):
            try:
                summary = meeting_summarizer.generate_summary(transcription['full_text'], meeting_title)
                result['summary'] = summary
                
                if summary.get('action_items'):
                    for action in summary['action_items']:
                        try:
                            task_manager.create_task(
                                title=action.get('task', 'Untitled Task'),
                                assignee=action.get('assignee', 'unassigned'),
                                deadline=action.get('deadline'),
                                created_by='UIWA_AUTO'
                            )
                        except Exception as e:
                            print(f"Failed to create task: {e}")
            except Exception as e:
                print(f"Summary generation failed: {e}")
        
        return jsonify(result)
    except Exception as e:
        print(f"Meeting transcription error: {e}")
        return jsonify({'transcription': {'full_text': 'Transcription unavailable'}, 'error': str(e), 'fallback': True}), 200

@app.route('/cliq/command', methods=['POST'])
def handle_cliq_command():
    try:
        data = request.json
        if data is None:
            return jsonify({'error': 'Invalid JSON'}), 400
        
        command = data.get('command', '')
        args = data.get('args', '')
        user_id = data.get('user_id', 'unknown')
        channel_id = data.get('channel_id', 'general')
        access_token = data.get('access_token')
        
        # Pass module dependencies to command handler
        deps = {
            'task_manager': task_manager,
            'meeting_summarizer': meeting_summarizer,
            'sentiment_analyzer': sentiment_analyzer,
            'knowledge_base': knowledge_base
        }
        
        result = cliq_commands.handle_slash_command(
            command, args, user_id, channel_id, deps=deps, access_token=access_token
        )
        
        return jsonify(result)
    
    except Exception as e:
        print(f"Cliq command error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/zoho/webhook/task', methods=['POST'])
def handle_zoho_webhook():
    try:
        data = request.json
        if data is None:
            return jsonify({'error': 'Invalid JSON'}), 400
        
        user_id = data.get('user_id', 'unknown')
        result = zoho_projects_sync.process_zoho_webhook(data, user_id)
        
        return jsonify(result)
    
    except Exception as e:
        print(f"Zoho webhook error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/projects/sync', methods=['POST'])
def sync_to_zoho():
    try:
        data = request.json
        if data is None:
            return jsonify({'error': 'Invalid JSON'}), 400
        
        task_data = data.get('task', {})
        user_id = data.get('user_id', 'unknown')
        
        result = zoho_projects_sync.sync_task_to_zoho(task_data, user_id, encryption=vault)
        
        return jsonify(result)
    
    except Exception as e:
        print(f"Zoho sync error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/admin/dashboard', methods=['GET'])
def admin_dashboard():
    try:
        # Get basic stats
        task_count = Task.query.count()
        knowledge_count = KnowledgeEntry.query.count()
        recent_tasks = Task.query.order_by(Task.created_at.desc()).limit(10).all()
        avg_mood = db.session.query(func.avg(SentimentLog.score)).scalar() or 0
        
        return jsonify({
            'status': 'success',
            'dashboard': {
                'total_tasks': task_count,
                'total_knowledge_entries': knowledge_count,
                'avg_team_mood': round(float(avg_mood), 2),
                'recent_tasks': [t.to_dict() for t in recent_tasks]
            }
        })
    except Exception as e:
        print(f"Admin dashboard error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/admin/users/<user_id>/token-status', methods=['GET'])
def check_token_status(user_id):
    try:
        expiry_info = oauth_token_manager.get_token_expiry_time(user_id)
        
        if not expiry_info:
            return jsonify({'status': 'not_configured'})
        
        return jsonify({
            'status': 'configured',
            'token_info': expiry_info
        })
    except Exception as e:
        print(f"Token status error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/admin/users/<user_id>/refresh-token', methods=['POST'])
def refresh_user_token(user_id):
    try:
        result = oauth_token_manager.get_valid_token(user_id)
        
        if result:
            return jsonify({'status': 'success', 'message': 'Token refreshed'})
        else:
            return jsonify({'status': 'error', 'message': 'Token refresh failed'})
    except Exception as e:
        print(f"Token refresh error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/integrations/status', methods=['GET'])
def integration_status():
    return jsonify({
        'zoho': {
            'oauth': zoho_oauth.is_configured(),
            'cliq': zoho_cliq.is_configured(),
            'projects': zoho_projects.is_configured(),
            'workdrive': zoho_workdrive.is_configured()
        },
        'ai': {
            'openai': bool(os.environ.get('OPENAI_API_KEY')),
            'speech_to_text': speech_to_text.is_configured()
        },
        'database': 'postgresql',
        'encryption': True
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

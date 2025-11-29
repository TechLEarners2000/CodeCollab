import os
import tempfile
from openai import OpenAI

class SpeechToText:
    def __init__(self):
        api_key = os.environ.get('OPENAI_API_KEY')
        self.client = OpenAI(api_key=api_key) if api_key else None
    
    def transcribe_audio(self, audio_file_path, language=None):
        if not self.client:
            return {'error': 'OpenAI API key not configured'}
        
        try:
            with open(audio_file_path, 'rb') as audio_file:
                kwargs = {
                    'model': 'whisper-1',
                    'file': audio_file,
                    'response_format': 'verbose_json'
                }
                
                if language:
                    kwargs['language'] = language
                
                response = self.client.audio.transcriptions.create(**kwargs)
            
            return {
                'text': response.text,
                'duration': getattr(response, 'duration', None),
                'language': getattr(response, 'language', language),
                'segments': getattr(response, 'segments', [])
            }
        
        except Exception as e:
            return {'error': f'Transcription failed: {str(e)}'}
    
    def transcribe_audio_bytes(self, audio_bytes, filename='audio.mp3', language=None):
        if not self.client:
            return {'error': 'OpenAI API key not configured'}
        
        try:
            suffix = '.' + filename.split('.')[-1] if '.' in filename else '.mp3'
            
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp_file:
                tmp_file.write(audio_bytes)
                tmp_path = tmp_file.name
            
            result = self.transcribe_audio(tmp_path, language)
            
            os.unlink(tmp_path)
            
            return result
        
        except Exception as e:
            return {'error': f'Transcription failed: {str(e)}'}
    
    def transcribe_meeting_audio(self, audio_file_path, detect_speakers=False):
        if not self.client:
            return {'error': 'OpenAI API key not configured'}
        
        transcription = self.transcribe_audio(audio_file_path)
        
        if 'error' in transcription:
            return transcription
        
        segments = transcription.get('segments', [])
        
        formatted_segments = []
        for i, segment in enumerate(segments):
            formatted_segments.append({
                'index': i,
                'start': segment.get('start', 0),
                'end': segment.get('end', 0),
                'text': segment.get('text', ''),
                'speaker': f"Speaker {i % 4 + 1}" if detect_speakers else None
            })
        
        return {
            'full_text': transcription.get('text', ''),
            'duration': transcription.get('duration'),
            'language': transcription.get('language'),
            'segments': formatted_segments
        }
    
    def translate_audio(self, audio_file_path):
        if not self.client:
            return {'error': 'OpenAI API key not configured'}
        
        try:
            with open(audio_file_path, 'rb') as audio_file:
                response = self.client.audio.translations.create(
                    model='whisper-1',
                    file=audio_file,
                    response_format='verbose_json'
                )
            
            return {
                'text': response.text,
                'duration': getattr(response, 'duration', None),
                'source_language': getattr(response, 'language', None)
            }
        
        except Exception as e:
            return {'error': f'Translation failed: {str(e)}'}
    
    def is_configured(self):
        return bool(self.client)

speech_to_text = SpeechToText()

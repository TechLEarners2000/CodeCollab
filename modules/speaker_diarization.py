"""Speaker diarization and identification for meetings"""

import re
from datetime import timedelta

class SpeakerDiarization:
    def __init__(self):
        self.speaker_patterns = [
            r'^([A-Z][a-zA-Z\s]+?):\s*',  # Name: speech pattern
            r'^Speaker\s+(\d+):\s*',       # Speaker 1: pattern
            r'\[([A-Z][a-zA-Z\s]+?)\]',    # [Name] pattern
        ]
        self.speakers = {}
        self.current_speaker = None
    
    def identify_speakers(self, transcript_text):
        """Identify speakers from transcript text"""
        lines = transcript_text.split('\n')
        speaker_info = []
        speaker_count = 0
        
        for line_num, line in enumerate(lines):
            line_stripped = line.strip()
            if not line_stripped:
                continue
            
            # Try to match speaker pattern
            speaker_match = self._match_speaker(line_stripped)
            
            if speaker_match:
                speaker_name = speaker_match
                if speaker_name not in self.speakers:
                    speaker_count += 1
                    self.speakers[speaker_name] = {
                        'id': speaker_count,
                        'name': speaker_name,
                        'line_count': 0,
                        'word_count': 0,
                        'first_appearance': line_num,
                        'segments': []
                    }
                
                # Extract speech content
                speech_content = self._extract_speech(line_stripped, speaker_match)
                if speech_content:
                    self.speakers[speaker_name]['line_count'] += 1
                    word_count = len(speech_content.split())
                    self.speakers[speaker_name]['word_count'] += word_count
                    self.speakers[speaker_name]['segments'].append({
                        'line': line_num,
                        'text': speech_content,
                        'word_count': word_count
                    })
                
                self.current_speaker = speaker_name
                speaker_info.append({
                    'line': line_num,
                    'speaker': speaker_name,
                    'speaker_id': self.speakers[speaker_name]['id'],
                    'text': speech_content
                })
        
        return speaker_info
    
    def _match_speaker(self, line):
        """Try to match speaker from line"""
        for pattern in self.speaker_patterns:
            match = re.search(pattern, line)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_speech(self, line, speaker_name):
        """Extract speech content after speaker identifier"""
        # Remove speaker prefix
        for pattern in self.speaker_patterns:
            line = re.sub(pattern, '', line, count=1)
        
        return line.strip()
    
    def get_speaker_summary(self):
        """Get summary of all identified speakers"""
        summary = []
        
        for speaker_name, info in sorted(
            self.speakers.items(), 
            key=lambda x: x[1]['word_count'], 
            reverse=True
        ):
            summary.append({
                'id': info['id'],
                'name': speaker_name,
                'word_count': info['word_count'],
                'line_count': info['line_count'],
                'avg_words_per_line': round(
                    info['word_count'] / info['line_count'] if info['line_count'] > 0 else 0, 2
                ),
                'percentage_of_speech': f"{round(100 * info['word_count'] / sum(s['word_count'] for s in self.speakers.values()), 1)}%"
            })
        
        return summary
    
    def attributed_transcript(self, transcript_text, speaker_info):
        """Create transcript with speaker attribution"""
        attributed_lines = []
        
        for entry in speaker_info:
            speaker_id = entry['speaker_id']
            speaker_name = entry['speaker']
            text = entry['text']
            
            attributed_lines.append(
                f"[{speaker_id}] {speaker_name}: {text}"
            )
        
        return '\n'.join(attributed_lines)
    
    def get_turn_taking_analysis(self, speaker_info):
        """Analyze turn-taking patterns"""
        if not speaker_info:
            return {}
        
        turns_by_speaker = {}
        for i, entry in enumerate(speaker_info):
            speaker = entry['speaker']
            if speaker not in turns_by_speaker:
                turns_by_speaker[speaker] = {'turns': 0, 'avg_turn_length': 0, 'turn_lengths': []}
            
            turns_by_speaker[speaker]['turn_lengths'].append(len(entry['text'].split()))
            turns_by_speaker[speaker]['turns'] += 1
        
        # Calculate averages
        for speaker, data in turns_by_speaker.items():
            if data['turn_lengths']:
                data['avg_turn_length'] = round(sum(data['turn_lengths']) / len(data['turn_lengths']), 1)
            del data['turn_lengths']
        
        return turns_by_speaker

speaker_diarization = SpeakerDiarization()

import os
import requests
from datetime import datetime, timedelta

class ZohoCalendarClient:
    def __init__(self):
        self.base_url = os.environ.get('ZOHO_CALENDAR_API_URL', 'https://calendar.zoho.com/api/v1')
    
    def _get_headers(self, access_token):
        return {
            'Authorization': f'Zoho-oauthtoken {access_token}',
            'Content-Type': 'application/json'
        }
    
    def get_calendars(self, access_token):
        url = f"{self.base_url}/calendars"
        
        try:
            response = requests.get(url, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to get calendars: {str(e)}'}
    
    def get_events(self, access_token, calendar_uid, start_date=None, end_date=None):
        url = f"{self.base_url}/calendars/{calendar_uid}/events"
        
        params = {}
        if start_date:
            params['range'] = {
                'start': start_date,
                'end': end_date or (datetime.fromisoformat(start_date) + timedelta(days=7)).isoformat()
            }
        
        try:
            response = requests.get(url, params=params, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to get events: {str(e)}'}
    
    def create_event(self, access_token, calendar_uid, event_data):
        url = f"{self.base_url}/calendars/{calendar_uid}/events"
        
        payload = {
            'eventdata': {
                'title': event_data.get('title'),
                'dateandtime': {
                    'start': event_data.get('start_time'),
                    'end': event_data.get('end_time'),
                    'timezone': event_data.get('timezone', 'UTC')
                }
            }
        }
        
        if event_data.get('description'):
            payload['eventdata']['description'] = event_data.get('description')
        
        if event_data.get('attendees'):
            payload['eventdata']['attendees'] = [
                {'email': email} for email in event_data.get('attendees', [])
            ]
        
        if event_data.get('reminder'):
            payload['eventdata']['reminders'] = [{
                'minutes': event_data.get('reminder', 15),
                'action': 'popup'
            }]
        
        try:
            response = requests.post(url, json=payload, headers=self._get_headers(access_token))
            response.raise_for_status()
            result = response.json()
            
            return {
                'event_id': result.get('events', [{}])[0].get('uid'),
                'link': result.get('events', [{}])[0].get('url')
            }
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to create event: {str(e)}'}
    
    def update_event(self, access_token, calendar_uid, event_uid, updates):
        url = f"{self.base_url}/calendars/{calendar_uid}/events/{event_uid}"
        
        payload = {'eventdata': updates}
        
        try:
            response = requests.put(url, json=payload, headers=self._get_headers(access_token))
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to update event: {str(e)}'}
    
    def delete_event(self, access_token, calendar_uid, event_uid):
        url = f"{self.base_url}/calendars/{calendar_uid}/events/{event_uid}"
        
        try:
            response = requests.delete(url, headers=self._get_headers(access_token))
            response.raise_for_status()
            return {'success': True}
        
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to delete event: {str(e)}'}
    
    def get_upcoming_meetings(self, access_token, calendar_uid, days=7):
        now = datetime.utcnow()
        end = now + timedelta(days=days)
        
        return self.get_events(
            access_token,
            calendar_uid,
            start_date=now.isoformat(),
            end_date=end.isoformat()
        )

zoho_calendar = ZohoCalendarClient()

import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_status():
    print("=" * 60)
    print("Testing Bot Status...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status Code: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    print()

def test_webhook_message():
    print("=" * 60)
    print("Testing Message Webhook (Command: create task)...")
    payload = {
        "type": "message",
        "message": "@UIWA create task Deploy production server for DevOps",
        "user_id": "john_doe",
        "channel_id": "engineering"
    }
    response = requests.post(f"{BASE_URL}/webhook", json=payload)
    print(f"Status Code: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    print()

def test_help_command():
    print("=" * 60)
    print("Testing Help Command...")
    payload = {
        "type": "message",
        "message": "@UIWA help",
        "user_id": "jane_smith",
        "channel_id": "general"
    }
    response = requests.post(f"{BASE_URL}/webhook", json=payload)
    print(f"Status Code: {response.status_code}")
    result = response.json()
    print(f"Type: {result['response']['type']}")
    print(result['response']['message'])
    print()

def test_list_tasks():
    print("=" * 60)
    print("Testing List Tasks Command...")
    payload = {
        "type": "message",
        "message": "@UIWA my tasks",
        "user_id": "john_doe",
        "channel_id": "engineering"
    }
    response = requests.post(f"{BASE_URL}/webhook", json=payload)
    print(f"Status Code: {response.status_code}")
    result = response.json()
    print(result['response']['message'])
    print()

def test_sentiment_analysis():
    print("=" * 60)
    print("Testing Sentiment Analysis...")
    messages = [
        "This is great! I'm so happy with the progress!",
        "I'm stressed about the deadline, need help urgently!",
        "Just a normal update on the project status."
    ]
    
    for msg in messages:
        payload = {
            "type": "message",
            "message": msg,
            "user_id": "test_user",
            "channel_id": "general"
        }
        response = requests.post(f"{BASE_URL}/webhook", json=payload)
        result = response.json()
        print(f"Message: {msg}")
        print(f"Sentiment: {result['sentiment']}")
        print()

def test_meeting_summary():
    print("=" * 60)
    print("Testing Meeting Summary...")
    payload = {
        "type": "meeting",
        "title": "Sprint Planning Meeting",
        "notes": """
        Discussed Q1 2025 goals and sprint priorities.
        Key decisions:
        - We will focus on the new dashboard feature
        - John will lead the backend development
        - Sarah will handle frontend components
        - Target completion date is March 15, 2025
        
        Action items:
        - John: Set up API endpoints by next week
        - Sarah: Create wireframes by Friday
        - Mike: Review security requirements
        """,
        "participants": ["John", "Sarah", "Mike"]
    }
    response = requests.post(f"{BASE_URL}/webhook", json=payload)
    print(f"Status Code: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    print()

def test_team_mood():
    print("=" * 60)
    print("Testing Team Mood Command...")
    payload = {
        "type": "message",
        "message": "@UIWA team mood",
        "user_id": "manager",
        "channel_id": "general"
    }
    response = requests.post(f"{BASE_URL}/webhook", json=payload)
    print(f"Status Code: {response.status_code}")
    result = response.json()
    print(result['response']['message'])
    print()

def test_knowledge_search():
    print("=" * 60)
    print("Testing Knowledge Search...")
    payload = {
        "type": "message",
        "message": "@UIWA search deployment",
        "user_id": "developer",
        "channel_id": "general"
    }
    response = requests.post(f"{BASE_URL}/webhook", json=payload)
    print(f"Status Code: {response.status_code}")
    result = response.json()
    print(result['response']['message'])
    print()

def test_api_tasks():
    print("=" * 60)
    print("Testing GET /api/tasks...")
    response = requests.get(f"{BASE_URL}/api/tasks?user_id=john_doe")
    print(f"Status Code: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    print()

def test_api_mood():
    print("=" * 60)
    print("Testing GET /api/mood...")
    response = requests.get(f"{BASE_URL}/api/mood?timeframe=week")
    print(f"Status Code: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    print()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("UIWA BOT - COMPREHENSIVE TEST SUITE")
    print("=" * 60 + "\n")
    
    try:
        test_status()
        test_webhook_message()
        test_help_command()
        test_list_tasks()
        test_sentiment_analysis()
        test_meeting_summary()
        test_team_mood()
        test_knowledge_search()
        test_api_tasks()
        test_api_mood()
        
        print("=" * 60)
        print("✅ ALL TESTS COMPLETED!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the bot server.")
        print("Make sure the server is running on http://127.0.0.1:5000")
    except Exception as e:
        print(f"❌ Error: {e}")

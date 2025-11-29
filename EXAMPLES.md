# UIWA Bot - Usage Examples

## Quick Test Commands

You can test the bot using curl or any HTTP client:

### 1. Check Bot Status
```bash
curl http://127.0.0.1:5000/
```

### 2. Create a Task
```bash
curl -X POST http://127.0.0.1:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "type": "message",
    "message": "@UIWA create task Update documentation for Sarah",
    "user_id": "john_doe",
    "channel_id": "engineering"
  }'
```

### 3. List Your Tasks
```bash
curl -X POST http://127.0.0.1:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "type": "message",
    "message": "@UIWA my tasks",
    "user_id": "john_doe",
    "channel_id": "engineering"
  }'
```

### 4. Get Help
```bash
curl -X POST http://127.0.0.1:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "type": "message",
    "message": "@UIWA help",
    "user_id": "user123",
    "channel_id": "general"
  }'
```

### 5. Analyze Sentiment
```bash
curl -X POST http://127.0.0.1:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "type": "message",
    "message": "I am really stressed about this urgent deadline!",
    "user_id": "developer1",
    "channel_id": "general"
  }'
```

### 6. View Team Mood
```bash
curl -X POST http://127.0.0.1:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "type": "message",
    "message": "@UIWA team mood",
    "user_id": "manager",
    "channel_id": "general"
  }'
```

### 7. Summarize Meeting Notes
```bash
curl -X POST http://127.0.0.1:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "type": "meeting",
    "title": "Sprint Planning Q1 2025",
    "notes": "Discussed goals. John handles backend. Sarah takes frontend. Deploy by March 15. Mike reviews security.",
    "participants": ["John", "Sarah", "Mike"]
  }'
```

### 8. Search Knowledge Base
```bash
curl -X POST http://127.0.0.1:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "type": "message",
    "message": "@UIWA search deployment process",
    "user_id": "newdev",
    "channel_id": "general"
  }'
```

## Direct API Access

### Get All Tasks
```bash
curl http://127.0.0.1:5000/api/tasks
```

### Get Tasks for a User
```bash
curl http://127.0.0.1:5000/api/tasks?user_id=john_doe&status=pending
```

### Get Team Mood Analytics
```bash
curl http://127.0.0.1:5000/api/mood?timeframe=week
```

### Search Knowledge Base
```bash
curl http://127.0.0.1:5000/api/knowledge?query=deployment
```

### Summarize Text
```bash
curl -X POST http://127.0.0.1:5000/api/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Long meeting notes go here...",
    "type": "bullet"
  }'
```

## Testing with Python

Run the included test suite:
```bash
python test_bot.py
```

## Natural Language Examples

The bot understands natural language for task creation:

- `@UIWA create task Deploy server for DevOps`
- `@UIWA add task Review PR for Alice`
- `@UIWA create task Send report tomorrow`
- `@UIWA my tasks`
- `@UIWA complete task 3`
- `@UIWA overdue`

## Notes

- The bot requires an OpenAI API key for AI-powered features (meeting summarization, advanced sentiment analysis)
- Without the API key, the bot still works but uses keyword-based fallbacks
- All data is stored in a local SQLite database (`uiwa_bot.db`)

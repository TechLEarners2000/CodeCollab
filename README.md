# UIWA Bot - Unified Intelligent Workplace Assistant

A Python-based intelligent workplace assistant bot with AI-powered capabilities for task management, meeting summaries, sentiment analysis, and knowledge base building.

## Features

### Core Modules

1. **Meeting Intelligence Module**
   - AI-powered meeting note summarization
   - Generates bullet points, key decisions, and action items
   - Automatically creates tasks from meeting action items

2. **Task & Workflow Automation**
   - Natural language task creation
   - Deadline tracking and status management
   - Overdue task detection
   - Upcoming deadline notifications

3. **AI Message Intelligence**
   - Real-time sentiment analysis
   - Tone detection (angry, stressed, confused, sad, urgent, positive)
   - Automatic flagging of critical messages

4. **Knowledge Base Builder**
   - Automatic knowledge extraction from conversations
   - Intelligent search and retrieval
   - Category-based organization

5. **Team Sentiment & Workload Analytics**
   - Team mood scoring
   - Emotion breakdown analysis
   - Health status reporting

## API Endpoints

### Bot Endpoints

- `GET /` - Bot status and module information
- `POST /webhook` - Main webhook for receiving messages and events

### Task Management

- `GET /api/tasks?user_id={id}&status={status}` - Get tasks
  - Parameters: `user_id` (default: 'all'), `status` (default: 'all')

### Analytics

- `GET /api/mood?channel_id={id}&timeframe={period}` - Get team mood data
  - Parameters: `channel_id` (default: 'all'), `timeframe` (day/week/month)

### Knowledge Base

- `GET /api/knowledge?query={search_term}` - Search knowledge base

### Utilities

- `POST /api/summarize` - Summarize text
  - Body: `{"text": "content to summarize", "type": "bullet|paragraph|action_items"}`

## Bot Commands

Commands can be sent to the bot using `@UIWA` prefix or `/uiwa`:

### Task Management
- `@UIWA create task [description] for [assignee]` - Create a new task
- `@UIWA my tasks` - List your tasks
- `@UIWA complete task [task_id]` - Mark task as complete
- `@UIWA overdue` - Show overdue tasks

### Knowledge Base
- `@UIWA search [query]` - Search the knowledge base
- `@UIWA find [topic]` - Find information on a topic

### Team Analytics
- `@UIWA mood` - Show team sentiment analysis
- `@UIWA team mood` - Show team mood report

### General
- `@UIWA help` - Show help message

## Examples

### Creating a Task
```json
POST /webhook
{
  "type": "message",
  "message": "@UIWA create task Deploy new feature for John",
  "user_id": "user123",
  "channel_id": "general"
}
```

### Summarizing Meeting Notes
```json
POST /webhook
{
  "type": "meeting",
  "title": "Sprint Planning",
  "notes": "Discussed Q1 goals. John will handle backend. Sarah takes frontend. Deploy by March 15.",
  "participants": ["John", "Sarah", "Mike"]
}
```

### Checking Team Mood
```json
POST /webhook
{
  "type": "message",
  "message": "@UIWA team mood",
  "user_id": "manager1",
  "channel_id": "general"
}
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. Run the application:
```bash
python main.py
```

The bot will be available at `http://0.0.0.0:5000`

## Database Schema

The bot uses SQLite with the following tables:

- **tasks** - Task management
- **knowledge_base** - Knowledge entries
- **sentiment_logs** - Sentiment analysis history
- **meeting_summaries** - Meeting summary archives

## Architecture

Based on the Software Requirements Specification (SRS), this implementation provides:

- **FR-1 to FR-4**: Meeting Intelligence (summarization, sentiment, auto-task creation)
- **FR-5 to FR-8**: Task & Workflow Automation (NLP task creation, tracking, deadline management)
- **FR-9 to FR-11**: Message Intelligence (tone analysis, critical flagging)
- **FR-15 to FR-17**: Team Sentiment Analytics (mood scoring, health reports)
- **FR-18 to FR-20**: Knowledge Base (auto-extraction, search)

## Future Enhancements

Phase 2 features planned:
- Integration with Zoho Cliq API
- Integration with Zoho Projects/Tasks API
- Zoho Calendar integration
- Gamification system (XP, badges, leaderboards)
- Admin dashboard with analytics
- Automated workflow triggers
- ML-based workload prediction

## License

MIT License

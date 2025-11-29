# UIWA Bot Project

## Overview
Unified Intelligent Workplace Assistant (UIWA Bot) - An AI-powered workplace assistant built with Python and Flask. This bot provides intelligent task management, meeting summarization, sentiment analysis, knowledge base capabilities, and full Zoho integration.

## Project Status
- **Created**: November 27, 2025
- **Status**: Production Ready with Zoho Integration
- **Stack**: Python 3.11, Flask, PostgreSQL, OpenAI API

## Architecture
The bot follows a modular architecture based on the SRS document:

### Core Modules
1. **Meeting Summarizer** (`modules/meeting_summarizer.py`) - AI-powered meeting note summarization
2. **Task Manager** (`modules/task_manager.py`) - Task creation, tracking, and deadline management
3. **Sentiment Analyzer** (`modules/sentiment_analyzer.py`) - Message sentiment and mood analysis
4. **Knowledge Base** (`modules/knowledge_base.py`) - Automatic knowledge extraction and search
5. **Bot Commands** (`modules/bot_commands.py`) - Natural language command parser

### Zoho Integration Modules
6. **Zoho OAuth** (`modules/zoho_oauth.py`) - OAuth 2.0 authentication with Zoho
7. **Zoho Cliq** (`modules/zoho_cliq.py`) - Cliq messaging and bot integration
8. **Zoho Projects** (`modules/zoho_projects.py`) - Task and project synchronization
9. **Zoho Calendar** (`modules/zoho_calendar.py`) - Calendar event management
10. **Zoho WorkDrive** (`modules/zoho_workdrive.py`) - Document storage and retrieval

### Utility Modules
11. **Speech-to-Text** (`modules/speech_to_text.py`) - OpenAI Whisper audio transcription
12. **Encryption** (`modules/encryption.py`) - Token vault and secure storage

### Database
PostgreSQL database with tables for:
- Tasks (task management with Zoho sync)
- Knowledge base entries (with WorkDrive links)
- Sentiment logs
- Meeting summaries
- Zoho tokens (encrypted)
- User settings (gamification, preferences)

## Key Features Implemented
✅ AI-powered meeting summarization with action item extraction
✅ Natural language task creation and management
✅ Real-time sentiment analysis with emotion detection
✅ Automatic knowledge extraction and retrieval
✅ Team mood tracking and analytics
✅ Webhook endpoint for message processing
✅ RESTful API for all major functions
✅ Zoho OAuth 2.0 integration
✅ Zoho Cliq bot messaging
✅ Zoho Projects task sync
✅ Zoho Calendar event management
✅ Zoho WorkDrive document storage
✅ Speech-to-Text (OpenAI Whisper)
✅ Secure token vault with encryption
✅ PostgreSQL database

## API Endpoints
### Core Endpoints
- `GET /` - Bot status and integration status
- `POST /webhook` - Main webhook for messages/meetings
- `GET /api/tasks` - Task management
- `GET /api/mood` - Team sentiment analytics
- `GET /api/knowledge` - Knowledge search
- `POST /api/summarize` - Text summarization

### Zoho Integration
- `GET /zoho/auth` - Start Zoho OAuth flow
- `GET /zoho/callback` - OAuth callback handler

### Speech-to-Text
- `POST /api/transcribe` - Transcribe audio file
- `POST /api/transcribe/meeting` - Transcribe + summarize meeting

### Status
- `GET /api/integrations/status` - Check all integration status

## Environment Variables
### Required
- `DATABASE_URL` - PostgreSQL connection string (auto-configured)
- `SESSION_SECRET` - Flask session secret

### Zoho Integration (Optional)
- `ZOHO_CLIENT_ID` - Zoho OAuth Client ID
- `ZOHO_CLIENT_SECRET` - Zoho OAuth Client Secret
- `ZOHO_REDIRECT_URI` - OAuth callback URL
- `ZOHO_CLIQ_BOT_TOKEN` - Cliq bot access token
- `ZOHO_PORTAL_ID` - Zoho Projects portal ID
- `ZOHO_WORKDRIVE_TEAM_ID` - WorkDrive team ID

### AI Services
- `OPENAI_API_KEY` - OpenAI API key for GPT and Whisper

## Technical Decisions
- **Python + Flask**: Chosen for rapid development and excellent AI library support
- **PostgreSQL**: Production-grade database with Replit integration
- **OpenAI API**: Used for NLP tasks (summarization, sentiment analysis, entity extraction, speech-to-text)
- **Zoho APIs**: Full integration for enterprise workplace features
- **Token Encryption**: Fernet-based encryption for secure credential storage
- **Modular Design**: Each major feature isolated in its own module for maintainability

## Recently Implemented Features (This Session)

### ✅ Completed
- **Error Queue System** (`modules/error_queue.py`) - SQLite-based retry queue for failed API calls with max retries
- **NLP Parser** (`modules/nlp_parser.py`) - Natural language intent detection and entity extraction for dates, people, priorities, tasks
- **Cliq Commands** (`modules/cliq_commands.py`) - Slash command handlers (/task, /summary, /mood, /knowledge, /help) with interactive card support
- **Zoho Projects Sync** (`modules/zoho_projects_sync.py`) - Bidirectional task sync with automatic token refresh and webhook handling
- **Background Retry Processor** - Automatic retry of failed Zoho API calls every 60 seconds
- **New API Endpoints**:
  - `POST /cliq/command` - Handle slash commands from Zoho Cliq
  - `POST /zoho/webhook/task` - Receive task updates from Zoho
  - `POST /projects/sync` - Sync local tasks to Zoho Projects

### 🔧 Technical Improvements
- All error handling uses error queue for resilience
- Token refresh automatic on expiration
- Graceful fallbacks for all external API failures
- Modular dependency injection for command handlers

### 📋 Not Yet Implemented
- Zoho WorkDrive file operations
- Speaker diarization for meetings
- Advanced sentiment analysis models
- Admin panel and gamification
- Deployment optimization

## User Preferences
- Works best with comprehensive error handling and graceful degradation
- Prefers modular, extensible architecture
- Values resilience and retry mechanisms over immediate failures

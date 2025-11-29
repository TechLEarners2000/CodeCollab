# UIWA Bot - Architecture Documentation

## 1. System Architecture Overview

### 1.1 Layered Architecture
```
┌─────────────────────────────────────────────┐
│         API Layer (Flask)                   │
│  /webhook, /api/*, /cliq/*, /zoho/*        │
└──────────────┬──────────────────────────────┘
               │
┌──────────────┴──────────────────────────────┐
│      Business Logic Layer (Modules)         │
│  - Task Manager                             │
│  - Sentiment Analyzer                       │
│  - Meeting Summarizer                       │
│  - Knowledge Base                           │
│  - NLP Parser                               │
└──────────────┬──────────────────────────────┘
               │
┌──────────────┴──────────────────────────────┐
│    Integration Layer (Zoho, OpenAI)         │
│  - Zoho OAuth, Cliq, Projects, Calendar     │
│  - OpenAI (GPT-3.5, Whisper)                │
│  - Error Queue & Retry System               │
└──────────────┬──────────────────────────────┘
               │
┌──────────────┴──────────────────────────────┐
│      Data Layer (PostgreSQL)                │
│  - Tasks, Sentiment Logs, Knowledge,        │
│  - Meeting Summaries, Tokens                │
└─────────────────────────────────────────────┘
```

### 1.2 Component Diagram

```
┌─────────────────────────────────────────────────────────┐
│                 UIWA Bot System                         │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  Cliq Chat   │  │ Zoho         │  │ Calendar     │  │
│  │  Interface   │  │ Projects     │  │ Events       │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
│         │                 │                  │          │
│         └─────────────────┼──────────────────┘          │
│                    ┌──────┴───────┐                     │
│                    │ Flask API    │                     │
│                    │ Endpoints    │                     │
│                    └──────┬───────┘                     │
│                           │                            │
│    ┌──────────────────────┼──────────────────────┐     │
│    │                      │                      │     │
│  ┌─┴──────┐  ┌─────────┐  │  ┌────────────────┐  │     │
│  │ Task   │  │Sentiment│  │  │   NLP Parser   │  │     │
│  │Manager │  │Analyzer │  │  │   (Intent +    │  │     │
│  └────────┘  └─────────┘  │  │    Entities)   │  │     │
│                            │  └────────────────┘  │     │
│  ┌──────────────┐  ┌─────┐│  ┌─────────────────┐ │     │
│  │   Meeting    │  │Know│││  │  Speaker       │ │     │
│  │  Summarizer  │  │ledge│  │  Diarization   │ │     │
│  └──────────────┘  └────┘│  └─────────────────┘ │     │
│                          │                      │     │
│    ┌─────────────────────┼──────────────────┐   │     │
│    │ Error Queue & Retry │                  │   │     │
│    │ (Exponential Backoff)                  │   │     │
│    └─────────────────────────────────────────   │     │
│                                                 │     │
│    ┌──────────────────────────────────────────┐ │     │
│    │  OAuth Token Manager                     │ │     │
│    │  Encryption & Vault                      │ │     │
│    └──────────────────────────────────────────┘ │     │
│                                                 │     │
│    ┌──────────────────────────────────────────┐ │     │
│    │  PostgreSQL Database                     │ │     │
│    │  (Tasks, Logs, Tokens, Knowledge Base)   │ │     │
│    └──────────────────────────────────────────┘ │     │
│                                                  │     │
└─────────────────────────────────────────────────┘     │
```

## 2. Data Flow Diagram (Level 2)

```
Process Flows:

1. MESSAGE RECEIVED:
   Cliq Message → Flask /webhook → Sentiment Analyzer
                                  → Knowledge Extractor
                                  → Response sent to Cliq

2. COMMAND RECEIVED:
   /task → NLP Parser (intent + entities)
        → Task Manager (create/update)
        → Zoho Projects Sync
        → Card Template → Cliq Response

3. MEETING PROCESSING:
   Meeting Audio/Notes → Speech-to-Text (Whisper)
                      → Speaker Diarization
                      → Meeting Summarizer
                      → Extract Action Items
                      → Create Tasks
                      → Sync to Zoho Projects
                      → Upload to WorkDrive
```

## 3. Data Model

```
User Input Flow:
1. Natural Language → NLP Parser
2. Extract: Intent, Dates, People, Priority
3. Match Intent → Appropriate Module
4. Process & Store in Database
5. Sync to External Systems
6. Return Formatted Card Response
```

### 3.1 Database Tables

```
tasks
├─ id (PK)
├─ title
├─ description
├─ assignee
├─ status (pending | in_progress | completed | cancelled)
├─ priority (low | medium | high)
├─ deadline
├─ zoho_task_id (for sync)
├─ created_by
├─ created_at
└─ updated_at

sentiment_logs
├─ id (PK)
├─ message
├─ user_id
├─ channel_id
├─ emotion (angry | stressed | confused | sad | urgent | positive | neutral)
├─ score (0-1)
├─ needs_attention
└─ created_at

knowledge_base
├─ id (PK)
├─ content
├─ category (technical | process | policy | general)
├─ keywords (JSON array)
├─ user_id
├─ channel_id
├─ workdrive_file_id
└─ created_at

meeting_summaries
├─ id (PK)
├─ title
├─ original_notes
├─ bullet_summary
├─ key_decisions
├─ action_items
├─ participants
├─ zoho_calendar_event_id
├─ workdrive_doc_id
└─ created_at

zoho_tokens
├─ id (PK)
├─ user_id
├─ access_token (encrypted)
├─ refresh_token (encrypted)
├─ expires_at
└─ created_at
```

## 4. Module Responsibilities

### 4.1 Core Modules

| Module | Responsibility |
|--------|-----------------|
| **TaskManager** | Create, update, retrieve tasks; sync with Zoho |
| **SentimentAnalyzer** | Analyze emotions; track team mood |
| **MeetingSummarizer** | Summarize meetings; extract action items |
| **KnowledgeBase** | Extract, categorize, search knowledge |
| **NLPParser** | Parse commands; extract entities |
| **SpeakerDiarization** | Identify speakers in transcripts |

### 4.2 Integration Modules

| Module | Responsibility |
|--------|-----------------|
| **ZohoOAuth** | Manage OAuth 2.0 authentication |
| **ZohoCliq** | Send messages and cards to Cliq |
| **ZohoProjects** | Sync tasks with Projects |
| **OAuthTokenManager** | Token refresh and rotation |
| **ErrorQueue** | Queue failed operations; retry |
| **CardTemplates** | Format responses as Cliq cards |

## 5. Error Handling Strategy

```
API Call Failure Flow:

1. Try API Call (with 5-second timeout)
   ↓ (Failure)
2. Add to Error Queue with Retry Count = 0
   ↓
3. Background Processor picks up job every 60 seconds
   ↓
4. Calculate backoff: delay = 10 * 2^retry_count (max 1 hour)
   ↓ (If backoff time passed)
5. Retry API Call
   ↓ (Still failing)
6. Increment Retry Count (max 3)
   ↓ (If max retries exceeded)
7. Mark job as permanently failed
   ↓
8. Return fallback response to user
```

## 6. Security Architecture

```
Token Security Flow:

1. User initiates Zoho OAuth
2. Authorization code received
3. Exchange code for tokens (access + refresh)
4. Encrypt tokens with Fernet + user-specific key
5. Store encrypted tokens in database
6. On API call:
   a. Retrieve encrypted tokens
   b. Decrypt tokens
   c. Check expiry; refresh if needed
   d. Use access token for API call
   e. Handle token rotation automatically
```

## 7. Deployment Architecture

```
Replit Environment:
┌──────────────────────────────┐
│     Replit Cloud             │
│                              │
│  ┌────────────────────────┐  │
│  │  Flask Application     │  │
│  │  (Python 3.11)         │  │
│  │  Port: 5000            │  │
│  └──────────────┬─────────┘  │
│                 │             │
│  ┌──────────────┴─────────┐  │
│  │  PostgreSQL Database   │  │
│  │  (Neon-backed)         │  │
│  └────────────────────────┘  │
│                              │
│  ┌────────────────────────┐  │
│  │  Background Worker     │  │
│  │  (Error Queue Retry)   │  │
│  └────────────────────────┘  │
│                              │
└──────────────────────────────┘
```

## 8. Performance Optimization

### 8.1 Database
- Indexes on `user_id`, `channel_id`, `created_at` columns
- Connection pooling (pool_size=20)
- Query optimization using select_only fields

### 8.2 Caching
- In-memory project cache for Zoho Projects
- Token cache with 1-hour expiry
- NLP model loaded once at startup

### 8.3 Async Processing
- Error queue processing in background thread
- Meeting summarization queued for large files
- Non-blocking Zoho API calls with retry

## 9. Monitoring & Logging

```
Logged Events:
- API request/response (with sanitized output)
- OpenAI API calls and usage
- Zoho API errors and retry attempts
- Database operations (INSERT, UPDATE on critical tables)
- Token refresh events
- Background job processing

Log Format:
[TIMESTAMP] [LEVEL] [MODULE] [MESSAGE]
Example: [2025-11-27T14:30:45.123Z] [ERROR] [ZohoProjectsSync] Failed to sync task, retrying...
```


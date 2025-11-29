# UML Diagrams - UIWA Bot

## 1. Class Diagram

```
┌─────────────────────────────────┐
│      TaskManager                │
├─────────────────────────────────┤
│ - db: SQLAlchemy                │
│ - Task: Model                   │
├─────────────────────────────────┤
│ + create_task(...)              │
│ + update_task_status(...)       │
│ + get_tasks(...)                │
│ + get_overdue_tasks(...)        │
│ - _get_db()                     │
│ - _get_task_model()             │
└─────────────────────────────────┘

┌──────────────────────────────────┐
│   SentimentAnalyzer              │
├──────────────────────────────────┤
│ - client: OpenAI                 │
│ - emotion_keywords: dict         │
├──────────────────────────────────┤
│ + analyze_message(...)           │
│ + get_team_mood(...)             │
│ - _analyze_with_ai(...)          │
│ - _log_sentiment(...)            │
│ - _calculate_health_status(...)  │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│   MeetingSummarizer              │
├──────────────────────────────────┤
│ - client: OpenAI                 │
│ - MeetingSummary: Model          │
├──────────────────────────────────┤
│ + generate_summary(...)          │
│ - _save_summary(...)             │
│ - _fallback_summary(...)         │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│   KnowledgeBase                  │
├──────────────────────────────────┤
│ - client: OpenAI                 │
│ - knowledge_triggers: list       │
├──────────────────────────────────┤
│ + extract_and_store(...)         │
│ + search(...)                    │
│ - _extract_with_ai(...)          │
│ - _is_knowledge_worthy(...)      │
│ - _extract_keywords_simple(...)  │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│   NLPParser                      │
├──────────────────────────────────┤
│ - intents: dict                  │
├──────────────────────────────────┤
│ + parse(text)                    │
│ - _extract_entities(...)         │
│ - _next_weekday(weekday)         │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│   ZohoProjectsSync               │
├──────────────────────────────────┤
│ - projects_cache: dict           │
│ - sync_interval: int             │
├──────────────────────────────────┤
│ + sync_task_to_zoho(...)         │
│ + update_task_from_zoho(...)     │
│ + process_zoho_webhook(...)      │
│ + process_retry_queue()          │
│ - _refresh_token(...)            │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│   ErrorQueue                     │
├──────────────────────────────────┤
│ - db_path: str                   │
│ - base_delay: int                │
│ - max_delay: int                 │
├──────────────────────────────────┤
│ + enqueue(...)                   │
│ + get_pending_jobs(...)          │
│ + mark_retry(...)                │
│ + mark_success(...)              │
│ - _calculate_backoff(...)        │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│   OAuthTokenManager              │
├──────────────────────────────────┤
│ - refresh_threshold: int         │
│ - token_cache: dict              │
├──────────────────────────────────┤
│ + get_valid_token(...)           │
│ + refresh_token(...)             │
│ + rotate_master_key(...)         │
│ + get_token_expiry_time(...)     │
│ - _is_token_expiring(...)        │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│   SpeakerDiarization             │
├──────────────────────────────────┤
│ - speaker_patterns: list         │
│ - speakers: dict                 │
├──────────────────────────────────┤
│ + identify_speakers(...)         │
│ + get_speaker_summary()          │
│ + attributed_transcript(...)     │
│ + get_turn_taking_analysis(...)  │
│ - _match_speaker(...)            │
│ - _extract_speech(...)           │
└──────────────────────────────────┘
```

## 2. Sequence Diagram - Task Creation via Cliq Command

```
User → Cliq → Flask App → NLP Parser → Task Manager → Zoho Sync → DB
 │      │        │            │            │            │        │
 └─/task─────────┤            │            │            │        │
                │            │            │            │        │
            parse_command────┤            │            │        │
                │ ◄──────────┴─ intent    │            │        │
                │              entities   │            │        │
                │                        │            │        │
            create_task─────────────────┤            │        │
                │                        │ ◄─────────┘        │
                │                        │  create new record │
                │                        │ ───────────────────┤
                │                        │                    │ ◄─ insert
                │ ◄─────────────────────┴──────────────────────────
                │   task_id, status
                │
            format_card
                │
            send_response─────────┤
                │                 │
                │ ◄───────────────┘
                │  (Cliq displays card)
```

## 3. Sequence Diagram - Meeting Summarization

```
Cliq User → Flask → Whisper → Meeting → Speaker → Task Manager → Zoho
    │        │        │        Summarizer Diarization    │       │
    │        │        │          │           │           │       │
audio/─►POST──────────┤          │           │           │       │
notes  │   webhook    │          │           │           │       │
       │              │          │           │           │       │
       │          transcribe     │           │           │       │
       │              │ ◄────────┘           │           │       │
       │              │  (transcript)        │           │       │
       │              │                      │           │       │
       │              │   identify_speakers  │           │       │
       │              └─────────────────────┤           │       │
       │                                     │ ◄─────────┘       │
       │              (speaker info)         │  summary          │
       │              ◄────────────────────┬─┘  action items    │
       │                                    │                    │
       │          extract action items      │                    │
       │                                    │                    │
       │          create_task for each item │                    │
       │                                    └────────────────────┤
       │                                                         │ ◄─ sync
       │                                                         │
       │ ◄────────────────────────────────────────────────────────
       │  response with summary + action items

```

## 4. Sequence Diagram - Token Refresh Flow

```
App → Token Manager → Encryption → Zoho OAuth → Zoho Servers
│        │              │            │           │
get_valid_token────────┤            │           │
│                      │            │           │
retrieve_from_vault───┤            │           │
│                      │ ◄──────────┘           │
│         (encrypted token)                     │
│                      │                        │
is_expiring_soon?─────┤                        │
│                      │ ◄──────────┘  (yes)   │
│                      │                        │
│         refresh_access_token─────────────────┤
│                      │            │           │
│                      │            │ ◄─────────
│                      │            │  new_access_token
│                      │                        │
│                      │ store_tokens           │
│                      └───────┤                │
│                              │ ◄──────┘ (encrypted)
│
return valid_token────┤
│ ◄─────────────────┘
```

## 5. Entity Relationship Diagram

```
┌─────────────────┐
│   tasks         │
├─────────────────┤
│ id (PK)         │
│ title           │
│ assignee ───────┼───┐
│ status          │   │
│ priority        │   │
│ deadline        │   │
│ created_by      │   │
│ created_at      │   │
│ updated_at      │   │
└─────────────────┘   │
                      │
        ┌─────────────┘
        │
        │ many-to-one
        │
┌───────┴───────────────┐
│  sentiment_logs       │
├──────────────────────┤
│ id (PK)              │
│ emotion              │
│ score                │
│ user_id              │
│ channel_id           │
│ needs_attention      │
│ created_at           │
└──────────────────────┘

┌─────────────────────┐
│  knowledge_base     │
├─────────────────────┤
│ id (PK)             │
│ content             │
│ category            │
│ keywords            │
│ user_id             │
│ channel_id          │
│ created_at          │
└─────────────────────┘

┌──────────────────────┐
│ meeting_summaries    │
├──────────────────────┤
│ id (PK)              │
│ title                │
│ bullet_summary       │ ◄─── linked to action_items
│ key_decisions        │      (foreign reference)
│ action_items         │
│ participants         │
│ created_at           │
└──────────────────────┘

┌──────────────────────┐
│   zoho_tokens        │
├──────────────────────┤
│ id (PK)              │
│ user_id (PK)         │
│ access_token (enc)   │
│ refresh_token (enc)  │
│ expires_at           │
│ created_at           │
└──────────────────────┘
```

## 6. State Machine - Task Lifecycle

```
     ┌──────────────────────────────┐
     │       Task Created           │
     │  (status = 'pending')        │
     └─────────────┬────────────────┘
                   │
                   │ update_status('in_progress')
                   ▼
     ┌──────────────────────────────┐
     │    Task In Progress          │
     │  (status = 'in_progress')    │
     └──┬────────────────────────┬──┘
        │                        │
        │ mark_complete()        │ cancel()
        │                        │
        ▼                        ▼
    ┌──────────────────┐  ┌──────────────────┐
    │ Task Completed   │  │  Task Cancelled  │
    │(status='complet')│  │(status='cancel') │
    └──────────────────┘  └──────────────────┘
        │                        │
        └────────────┬───────────┘
                     │
              archive/delete
                     ▼
            ┌──────────────────┐
            │   Task Archived  │
            │  (removed from   │
            │   active list)   │
            └──────────────────┘
```

## 7. State Machine - OAuth Token Lifecycle

```
┌─────────────────────────────┐
│   Tokens Not Available      │
│   (user not authenticated)  │
└────────────┬────────────────┘
             │
             │ user initiates OAuth
             ▼
┌──────────────────────────────┐
│   Authorization In Progress  │
│   (awaiting user consent)    │
└────────────┬────────────────┘
             │
             │ user grants access
             ▼
┌──────────────────────────────┐
│  Tokens Valid & Stored       │
│  (access + refresh tokens)   │
└──┬──────────────────────┬────┘
   │                      │
   │ token age < 5 min    │ token expiring soon
   │ before expiry        │ (within threshold)
   │                      │
   ▼                      ▼
┌────────────────┐   ┌──────────────────┐
│ Token Valid    │   │ Token Refreshing │
│ (use as-is)    │   │ (getting new)    │
└────────────────┘   └────────┬─────────┘
                               │
                        after successful refresh
                               ▼
                        ┌──────────────────┐
                        │ Token Valid      │
                        │ (refreshed)      │
                        └──────────────────┘
```


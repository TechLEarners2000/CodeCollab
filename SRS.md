# Software Requirements Specification (SRS)
## UIWA Bot - Unified Intelligent Workplace Assistant

**Document Version:** 2.0  
**Date:** November 27, 2025  
**Project:** UIWA Bot for Zoho Cliq  

---

## 1. Introduction

### 1.1 Purpose
UIWA Bot is an AI-powered workplace assistant designed to integrate seamlessly with Zoho Cliq and the broader Zoho ecosystem. It provides intelligent task management, meeting intelligence, real-time sentiment analysis, knowledge base capabilities, and team mood tracking to enhance workplace collaboration and productivity.

### 1.2 Scope
The UIWA Bot provides:
- Intelligent meeting summarization with action item extraction
- Natural language task creation and management
- Real-time sentiment analysis with team mood tracking
- Automatic knowledge extraction and intelligent search
- Full bidirectional Zoho ecosystem integration (Cliq, Projects, Calendar, WorkDrive)
- Secure OAuth 2.0 authentication with encrypted token management
- Graceful degradation when external services fail
- Speech-to-text transcription via OpenAI Whisper
- Interactive command interface via Zoho Cliq slash commands

### 1.3 Definitions
- **Graceful Degradation**: System continues functioning with reduced capabilities when external services fail
- **Sentiment Analysis**: AI-powered emotion detection from text messages
- **Speaker Diarization**: Automatic identification of speakers in meeting transcripts
- **Bidirectional Sync**: Real-time synchronization of data between local database and Zoho services
- **NLP**: Natural Language Processing for intent detection and entity extraction

---

## 2. Functional Requirements

### 2.1 Meeting Intelligence
| Requirement | Description |
|-------------|-------------|
| FR-M1 | System shall accept meeting notes in text or audio format |
| FR-M2 | System shall generate bullet-point summaries automatically |
| FR-M3 | System shall extract key decisions made during meeting |
| FR-M4 | System shall identify and extract action items with assignees |
| FR-M5 | System shall perform speaker diarization on audio transcripts |
| FR-M6 | System shall automatically create tasks from action items |

### 2.2 Task Management
| Requirement | Description |
|-------------|-------------|
| FR-T1 | System shall support natural language task creation (e.g., "@UIWA create task...") |
| FR-T2 | System shall track task status (pending, in_progress, completed, cancelled) |
| FR-T3 | System shall support task assignment and deadline management |
| FR-T4 | System shall bidirectionally sync tasks with Zoho Projects |
| FR-T5 | System shall support priority levels (low, medium, high) |
| FR-T6 | System shall detect overdue tasks and send alerts |

### 2.3 Sentiment Analysis
| Requirement | Description |
|-------------|-------------|
| FR-S1 | System shall detect emotions: angry, stressed, confused, sad, urgent, positive, neutral |
| FR-S2 | System shall score emotional intensity from 0-1 |
| FR-S3 | System shall track team mood across time periods (day, week, month) |
| FR-S4 | System shall flag messages requiring immediate attention |
| FR-S5 | System shall calculate team mood trends (improving/declining/stable) |
| FR-S6 | System shall provide emotion breakdown analytics |

### 2.4 Knowledge Base
| Requirement | Description |
|-------------|-------------|
| FR-K1 | System shall automatically extract reusable knowledge from conversations |
| FR-K2 | System shall categorize knowledge: technical, process, policy, general |
| FR-K3 | System shall index and search knowledge entries |
| FR-K4 | System shall link knowledge entries to WorkDrive documents |
| FR-K5 | System shall support keyword-based and semantic search |
| FR-K6 | System shall automatically tag knowledge with relevant keywords |

### 2.5 Zoho Integration
| Requirement | Description |
|-------------|-------------|
| FR-Z1 | System shall authenticate with Zoho via OAuth 2.0 |
| FR-Z2 | System shall support slash commands in Zoho Cliq (/task, /summary, /mood, /knowledge) |
| FR-Z3 | System shall sync tasks bidirectionally with Zoho Projects |
| FR-Z4 | System shall receive webhook updates from Zoho in real-time |
| FR-Z5 | System shall store and schedule events in Zoho Calendar |
| FR-Z6 | System shall upload meeting summaries to Zoho WorkDrive |

### 2.6 NLP & Command Parsing
| Requirement | Description |
|-------------|-------------|
| FR-N1 | System shall parse natural language commands and extract intent |
| FR-N2 | System shall extract entities: dates, people, priorities, tasks |
| FR-N3 | System shall support relative dates (tomorrow, next week, in 5 days) |
| FR-N4 | System shall handle date formats: MM/DD/YYYY, natural language |
| FR-N5 | System shall extract assignee names and email addresses |
| FR-N6 | System shall map user input to specific system commands |

### 2.7 Security
| Requirement | Description |
|-------------|-------------|
| FR-SEC1 | System shall encrypt all OAuth tokens using Fernet encryption |
| FR-SEC2 | System shall implement token expiry validation and refresh |
| FR-SEC3 | System shall support automatic token rotation |
| FR-SEC4 | System shall never log or expose secrets/tokens |
| FR-SEC5 | System shall validate webhook signatures from Zoho |
| FR-SEC6 | System shall implement rate limiting on API endpoints |

---

## 3. Non-Functional Requirements

### 3.1 Performance
| Requirement | Description |
|-------------|-------------|
| NFR-P1 | Meeting summarization shall complete within 10 seconds |
| NFR-P2 | Sentiment analysis shall process message within 2 seconds |
| NFR-P3 | Knowledge search shall return results within 500ms |
| NFR-P4 | Task sync to Zoho shall complete within 5 seconds |
| NFR-P5 | API response time shall not exceed 3 seconds at 95th percentile |

### 3.2 Reliability
| Requirement | Description |
|-------------|-------------|
| NFR-R1 | System uptime shall be 99.5% or higher |
| NFR-R2 | System shall gracefully degrade when OpenAI API is unavailable |
| NFR-R3 | System shall retry failed Zoho API calls with exponential backoff |
| NFR-R4 | System shall never lose task data even during external API failures |
| NFR-R5 | System shall maintain data consistency with Zoho Projects |

### 3.3 Scalability
| Requirement | Description |
|-------------|-------------|
| NFR-S1 | System shall support 1000+ concurrent users |
| NFR-S2 | System shall handle 10,000+ tasks in database |
| NFR-S3 | Database queries shall execute in < 100ms with proper indexing |
| NFR-S4 | System shall auto-scale based on load |

### 3.4 Availability
| Requirement | Description |
|-------------|-------------|
| NFR-A1 | System shall be accessible 24/7 |
| NFR-A2 | Critical features shall work even with partial service degradation |
| NFR-A3 | System shall queue failed API calls for later retry |
| NFR-A4 | User shall receive status updates on queued operations |

### 3.5 Maintainability
| Requirement | Description |
|-------------|-------------|
| NFR-M1 | Code shall be modular with clear separation of concerns |
| NFR-M2 | All modules shall have comprehensive docstrings |
| NFR-M3 | Error messages shall be clear and actionable |
| NFR-M4 | System shall log all critical operations for debugging |

---

## 4. External Interface Requirements

### 4.1 API Endpoints
- `POST /webhook` - Main event handler
- `POST /cliq/command` - Slash command handler
- `POST /zoho/webhook/task` - Zoho task update webhook
- `POST /projects/sync` - Sync tasks to Zoho
- `GET /api/tasks` - Retrieve tasks
- `GET /api/mood` - Get team sentiment
- `GET /api/knowledge` - Search knowledge base

### 4.2 External Systems
- **Zoho Cliq**: Message platform integration
- **Zoho Projects**: Task management synchronization
- **Zoho Calendar**: Event management
- **Zoho WorkDrive**: Document storage
- **OpenAI API**: GPT-3.5-turbo, Whisper
- **PostgreSQL**: Data persistence

---

## 5. Assumptions & Constraints

### 5.1 Assumptions
1. All users have valid Zoho accounts
2. Zoho APIs will be available > 99% of the time
3. OpenAI API availability is > 99%
4. Users have stable internet connectivity
5. Meeting audio is in English (primary language)
6. Team communication happens primarily on Zoho Cliq

### 5.2 Constraints
1. System is limited by OpenAI API rate limits (150 RPM for GPT, 50 RPM for Whisper)
2. Meeting audio files must be < 25 MB (Whisper limit)
3. Task names limited to 500 characters
4. Knowledge entries limited to text (no binary files)
5. OAuth tokens expire every 3600 seconds (1 hour)
6. Database queries must complete within 5 seconds

---

## 6. System Evolution (Future Scope)

### Phase 2 Features
- Admin panel with user management
- Gamification system with leaderboards and XP
- Advanced sentiment model with fine-tuning
- Multi-language support (Spanish, French, German)
- Slack integration alongside Zoho Cliq
- Advanced speaker diarization with voice profiles
- Real-time meeting transcription
- AI-powered meeting notes generation

### Phase 3 Features
- Custom AI models trained on company data
- Predictive analytics for project timeline
- Automated meeting scheduling
- Integration with other calendar systems
- Mobile app for iOS and Android
- Desktop application for Windows/Mac

---

## 7. Glossary

| Term | Definition |
|------|-----------|
| **UIWA** | Unified Intelligent Workplace Assistant |
| **OAuth** | Open standard for secure authentication |
| **Fernet** | Symmetric encryption method (AES-128) |
| **Diarization** | Process of identifying different speakers |
| **NLP** | Natural Language Processing |
| **SRS** | Software Requirements Specification |
| **DFD** | Data Flow Diagram |

---

## Approval Sign-Off

| Role | Name | Date |
|------|------|------|
| Product Owner | UIWA Team | Nov 27, 2025 |
| Technical Lead | Agent | Nov 27, 2025 |


## ADDED Requirements

### Requirement: Polling-based message detection
The system SHALL poll `boss chat` at configurable intervals to detect conversations with unread messages. New unread messages SHALL trigger the analysis and response pipeline.

#### Scenario: Single new message detected
- **WHEN** polling detects a conversation with unreadMsgCount 1
- **THEN** the system SHALL fetch the full chat history via `boss chatmsg` and queue it for AI analysis

#### Scenario: Multiple messages from same HR
- **WHEN** polling detects a conversation with unreadMsgCount 4
- **THEN** the system SHALL treat all 4 messages as a single processing unit with one AI analysis

#### Scenario: Multiple conversations with new messages
- **WHEN** polling detects 3 conversations with unread messages
- **THEN** the system SHALL process them sequentially with an inter-processing delay of 2-5 minutes

### Requirement: Three-tier response strategy
The system SHALL classify each new HR message into one of three response tiers: `auto_reply`, `notify_user`, or `urgent_notify`. Classification SHALL be based on AI analysis of message intent.

#### Scenario: Routine message triggers auto_reply
- **WHEN** HR message content is greeting, basic information confirmation, or question answerable from resume AND AI confidence > configured threshold
- **THEN** the system SHALL generate a reply draft and send it via `boss reply` through Bridge

#### Scenario: Interview intent triggers notify_user
- **WHEN** AI analysis detects interview invitation intent (keywords: interview, meeting, scheduling)
- **THEN** the system SHALL classify as notify_user, generate a reply draft, and prominently highlight it in the daily report WITHOUT sending

#### Scenario: Salary discussion triggers notify_user
- **WHEN** AI analysis detects salary negotiation or sensitive topic
- **THEN** the system SHALL classify as notify_user and include in the daily report WITHOUT sending

#### Scenario: Offer or urgent request triggers urgent_notify
- **WHEN** AI analysis detects offer communication or urgent request from HR
- **THEN** the system SHALL classify as urgent_notify and highlight it at the top of the daily report

### Requirement: Conversation depth management
The system SHALL track conversation round count and progressively reduce automation as depth increases. Rounds 1-3 use normal auto_reply thresholds, rounds 4-5 require higher confidence, and round 6+ SHALL disable auto_reply entirely.

#### Scenario: Early conversation auto-replies freely
- **WHEN** conversation depth is 2 AND AI confidence is 0.75
- **THEN** the system SHALL auto_reply

#### Scenario: Mid-depth requires higher confidence
- **WHEN** conversation depth is 4 AND AI confidence is 0.75
- **THEN** the system SHALL classify as notify_user (confidence below 0.85 mid-depth threshold)

#### Scenario: Deep conversation disables auto-reply
- **WHEN** conversation depth is 6 or greater
- **THEN** the system SHALL classify all messages as notify_user regardless of confidence

### Requirement: Conversation context persistence
The system SHALL maintain a per-conversation state file tracking round count, message history summary, auto_reply count, and current stage. For conversations exceeding 8 rounds, the system SHALL use AI-generated summaries to compress context.

#### Scenario: New conversation initialization
- **WHEN** a previously unknown HR sends a message
- **THEN** the system SHALL create a new conversation state file with depth=1

#### Scenario: Deep conversation context compression
- **WHEN** conversation depth reaches 9
- **THEN** the system SHALL send only the last 5 rounds of messages in full plus an AI-generated summary of earlier rounds in the analysis prompt

### Requirement: Interview stage lifecycle
When interview intent is detected, the system SHALL transition the conversation to interview stage and disable all auto-reply. The system SHALL extract interview metadata (time, location, interviewer) and track the full interview lifecycle.

#### Scenario: Interview detection transitions stage
- **WHEN** AI analysis detects an interview invitation with specific time and location
- **THEN** the conversation stage SHALL become "interview_scheduled" with extracted metadata

#### Scenario: Pre-interview reminder
- **WHEN** an interview is scheduled for tomorrow AND the configured reminder is enabled
- **THEN** the daily report SHALL include a prominent interview reminder with preparation materials generated using the cached job detail JD text (fetched during L2 scoring)

#### Scenario: Post-interview follow-up suggestion
- **WHEN** an interview date has passed by 24 hours AND no follow-up has been sent
- **THEN** the daily report SHALL suggest sending a thank-you message with an AI-generated draft

#### Scenario: Post-interview silence marks cold
- **WHEN** 7 days have passed since the interview with no HR response
- **THEN** the conversation SHALL be marked as potentially dead and excluded from active polling

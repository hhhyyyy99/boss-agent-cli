## ADDED Requirements

### Requirement: Event-driven daily scheduling
The system SHALL trigger the daily job pipeline when Bridge is connected and today's run has not yet completed and current time is past the configured daily schedule time, or immediately upon Bridge connection if today's run has not yet completed (catch-up). The system SHALL run at most once per calendar day.

#### Scenario: Bridge connects at or after daily time
- **WHEN** Bridge daemon reports extension connected AND today's run has not executed AND (current time is past the configured schedule time OR Bridge was previously offline)
- **THEN** the daily job pipeline SHALL start immediately

#### Scenario: Bridge offline at schedule time
- **WHEN** the configured daily schedule time is reached AND Bridge is not connected
- **THEN** the scheduler SHALL wait for Bridge connection without executing

#### Scenario: Run already completed today
- **WHEN** Bridge connects AND today's run has already been executed
- **THEN** the scheduler SHALL NOT trigger another run

### Requirement: Daily pipeline and polling loop coordination
The daily job pipeline (search → score → apply → report) and the conversation polling loop (detect messages → reply) SHALL run independently. The polling loop SHALL continue during daily pipeline execution. If the daily pipeline triggers a new apply that generates an HR reply during the polling window, the next polling cycle SHALL pick it up normally.

#### Scenario: Daily pipeline runs during active polling hours
- **WHEN** the daily pipeline executes at 09:00 AND the polling loop is active (09:00-21:00)
- **THEN** both SHALL run concurrently without blocking each other

#### Scenario: Polling detects message during pipeline apply phase
- **WHEN** the polling loop detects an unread message while the daily pipeline is executing apply operations
- **THEN** the message SHALL be queued and processed after the current apply operation completes with inter-processing delay applied

### Requirement: Conversation polling interval
The system SHALL poll conversation status at a configurable interval during active hours. The polling SHALL use `boss chat` via httpx channel.

#### Scenario: New messages detected
- **WHEN** polling detects unreadMsgCount > 0 for any conversation
- **THEN** the conversation SHALL be queued for AI analysis and response handling

#### Scenario: No new messages
- **WHEN** polling detects no unread messages across all conversations
- **THEN** the system SHALL wait until the next poll interval

#### Scenario: Outside active hours
- **WHEN** current time is outside configured active hours (default 09:00-21:00)
- **THEN** the polling loop SHALL suspend until active hours resume

### Requirement: Health check on startup
The system SHALL verify prerequisites before executing any pipeline step. The system SHALL log failures and report them in the daily report.

#### Scenario: All checks pass
- **WHEN** health check runs AND Bridge is connected AND BOSS login state is valid AND AI service is reachable
- **THEN** the pipeline SHALL proceed with all steps

#### Scenario: Bridge check fails
- **WHEN** health check runs AND Bridge is not connected
- **THEN** write operations (apply, reply) SHALL be disabled AND read-only operations (watch, score, report) SHALL continue

#### Scenario: Login state expired
- **WHEN** health check detects AUTH_EXPIRED AND Bridge is connected
- **THEN** the system SHALL attempt automatic token renewal via Bridge cookies

#### Scenario: Login state expired without Bridge
- **WHEN** health check detects AUTH_EXPIRED AND Bridge is not connected
- **THEN** all operations SHALL be paused and the daily report SHALL prominently display a re-login reminder

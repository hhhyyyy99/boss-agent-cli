## ADDED Requirements

### Requirement: Daily report generation
The system SHALL generate a Markdown daily report after each pipeline execution. The report SHALL be saved to the configured output directory with a date-based filename.

#### Scenario: Report after successful pipeline run
- **WHEN** a daily pipeline completes all steps
- **THEN** a report file named `求职日报-YYYY-MM-DD.md` SHALL be created in the configured output directory

#### Scenario: Report after partial pipeline run
- **WHEN** a daily pipeline runs but some steps fail (e.g., apply blocked by platform limit)
- **THEN** the report SHALL still be generated with error details in the health status section

### Requirement: Report content sections
The report SHALL contain: overview metrics, today's auto-applied jobs with match scores, jobs pending user decision, conversations needing follow-up, interview tracking, system health status, and user feedback markers.

#### Scenario: Complete report structure
- **WHEN** a report is generated after a full pipeline run
- **THEN** it SHALL contain sections: overview metrics table, auto-applied jobs list, suggested jobs list, follow-up conversations, interview section, and system health status

#### Scenario: Report with auto-reply records
- **WHEN** the system auto-replied to HR messages during today's run
- **THEN** the report SHALL include a section listing each reply with the HR message, AI-generated response, and a feedback checkbox [ ] for the user to mark

#### Scenario: Report with interview reminder
- **WHEN** an interview is scheduled within the configured reminder window
- **THEN** the report SHALL prominently display the interview reminder at the top of the interview section

### Requirement: User feedback integration in report
Each action recorded in the report (applied jobs, auto-replies) SHALL include a markdown checkbox `[ ]` that the user can change to `[x]` to flag as incorrect. The system SHALL parse these markers on the next run.

#### Scenario: User marks an apply as incorrect
- **WHEN** a report contains `- **XX Technology** · Golang · Score 87 [x]` AND the system parses the report on next run
- **THEN** "XX Technology" SHALL be recorded in the feedback system for future decision context

#### Scenario: User marks a reply as inappropriate
- **WHEN** a report contains an auto-reply entry with `[x]` in the reply feedback column
- **THEN** the conversation context and message type SHALL be recorded to influence future reply decisions

### Requirement: System health status in report
The report SHALL include a health status table showing Bridge connectivity, login state, AI service availability, daily execution status, and remaining apply quota.

#### Scenario: All systems healthy
- **WHEN** all health checks pass
- **THEN** the health table SHALL show green status for all items

#### Scenario: Bridge offline
- **WHEN** Bridge daemon is not running or extension is disconnected
- **THEN** the health table SHALL show a warning for Bridge status with a note that write operations are paused

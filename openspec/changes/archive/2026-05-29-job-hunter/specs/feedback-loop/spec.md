## ADDED Requirements

### Requirement: Report-based user feedback parsing
The system SHALL parse the previous day's report file to detect user feedback markers. Checkboxes changed from `[ ]` to `[x]` SHALL be interpreted as user corrections. The system SHALL extract feedback from the Markdown report using strict line-pattern matching. Lines not matching the expected format SHALL be silently ignored. Additionally, the system SHALL support a standalone `feedback.json` file as an alternative feedback channel for users who prefer structured editing.

#### Scenario: User marks a company skip via report checkbox
- **WHEN** the previous report contains `- **ZZ Outsourcing** · Score 78 [x]` matching the expected checkbox pattern in the applied section
- **THEN** "ZZ Outsourcing" SHALL be added to the feedback store with action "skip"

#### Scenario: User edits report with formatting changes
- **WHEN** the previous report has been edited and the checkbox line no longer matches the expected pattern
- **THEN** the system SHALL silently skip that line without error

#### Scenario: User uses JSON feedback file
- **WHEN** feedback.json contains `{"skipped_companies": ["ZZ Outsourcing"]}`
- **THEN** the system SHALL merge JSON feedback with report-parsed feedback, with JSON taking precedence for conflicts

### Requirement: Configuration-based pre-rules
The system SHALL read user-configured blacklists, whitelists, and preference rules from config.yaml and apply them before AI scoring. Blacklisted companies SHALL be filtered out. Whitelisted companies SHALL receive a score bonus.

#### Scenario: Blacklist filtering
- **WHEN** config contains company_blacklist: ["ZZ Outsourcing", "DD Training"]
- **THEN** jobs from these companies SHALL be excluded during L1 filtering

#### Scenario: Whitelist boosting
- **WHEN** config contains company_whitelist: ["Tencent Technology"]
- **THEN** jobs from this company SHALL receive a score bonus during ranking

### Requirement: Feedback injection into AI decisions
The system SHALL include accumulated user feedback as context in AI decision prompts. This SHALL influence match scoring and reply classification without explicit rules.

#### Scenario: AI learns from past skips
- **WHEN** a new job resembles a previously skipped job (similar company type or industry) AND AI matching prompt includes feedback history
- **THEN** the AI SHALL be informed by past user preferences in its scoring

#### Scenario: AI learns from reply corrections
- **WHEN** AI generates a reply decision AND feedback history contains a similar context that the user previously marked as inappropriate
- **THEN** the AI SHALL be more conservative and lean toward notify_user

## ADDED Requirements

### Requirement: Boss reply command
The boss-agent-cli SHALL provide a `boss reply` command that sends a text message to an existing conversation. The command SHALL accept a security_id and a message body. The command SHALL internally resolve the gid (conversation ID) via friend_list lookup. The message SHALL be sent via the Bridge channel (user's real Chrome browser).

#### Scenario: Sending a reply to existing conversation
- **WHEN** user executes `boss reply <security_id> --message "Hello"` AND gid is resolved from friend_list
- **THEN** the message SHALL be sent to the specified contact via Bridge

#### Scenario: Reply with missing message
- **WHEN** user executes `boss reply <security_id>` without --message
- **THEN** the command SHALL return error code INVALID_PARAM

#### Scenario: Security ID not in friend list
- **WHEN** user executes `boss reply <security_id>` AND the security_id cannot be found in friend_list
- **THEN** the command SHALL return error code JOB_NOT_FOUND

#### Scenario: Bridge not connected
- **WHEN** user executes `boss reply` AND Bridge daemon is not running or extension is not connected
- **THEN** the command SHALL return an error indicating Bridge is required

### Requirement: Message sending via Bridge channel
The boss-agent-cli SHALL send chat messages through the Bridge channel. If the API endpoint is discovered, it SHALL use BridgeClient.fetch_json() to proxy the API call with real browser cookies. If the API endpoint is unavailable, the system SHALL fall back to DOM-based sending via BridgeClient.evaluate().

#### Scenario: API-based sending
- **WHEN** `boss reply` constructs its request AND the send_message API endpoint is configured
- **THEN** it SHALL use BridgeClient.fetch_json() with the configured endpoint URL, method, and body

#### Scenario: DOM-based fallback
- **WHEN** the send_message API endpoint is not available or fails
- **THEN** the system SHALL fall back to navigating to the chat page and using BridgeClient.evaluate() to fill the input field and click the send button

### Requirement: Compliance gating for reply
The `boss reply` command SHALL be subject to compliance gating. In low_risk_mode, it SHALL be blocked. Users SHALL configure `low_risk_mode: false` to enable it.

#### Scenario: Low risk mode blocks reply
- **WHEN** low_risk_mode is true AND user executes `boss reply`
- **THEN** the command SHALL return COMPLIANCE_BLOCKED

#### Scenario: Low risk mode disabled allows reply
- **WHEN** low_risk_mode is false AND user executes `boss reply`
- **THEN** the command SHALL proceed with sending

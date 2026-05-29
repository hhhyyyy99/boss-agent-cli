## ADDED Requirements

### Requirement: Bridge-based login extraction
The boss-agent-cli SHALL provide a `boss login --bridge` command that extracts BOSS Zhipin authentication cookies from the user's Chrome browser via the Bridge extension and stores them as the local login token.

#### Scenario: Successful token extraction
- **WHEN** Bridge is connected AND Chrome has a valid BOSS Zhipin session AND user executes `boss login --bridge`
- **THEN** the CLI SHALL extract cookies from Chrome via Bridge, store them as the local token, and report success

#### Scenario: Bridge not connected
- **WHEN** Bridge daemon is not running or extension is not connected AND user executes `boss login --bridge`
- **THEN** the command SHALL return an error indicating Bridge is required

#### Scenario: No valid BOSS session in Chrome
- **WHEN** Bridge is connected BUT Chrome does not have a valid BOSS Zhipin login session
- **THEN** the command SHALL return AUTH_REQUIRED with a message to log in on zhipin.com first

### Requirement: Automatic token renewal
The system SHALL automatically attempt token renewal via Bridge when the CLI token is expired but Bridge reports a valid Chrome session. This SHALL happen during health checks without user intervention.

#### Scenario: Automatic renewal succeeds
- **WHEN** `boss status --live` returns AUTH_EXPIRED AND Bridge is connected AND Chrome has valid cookies
- **THEN** the system SHALL extract cookies and renew the token without user action

#### Scenario: Automatic renewal fails
- **WHEN** `boss status --live` returns AUTH_EXPIRED AND Bridge is not connected
- **THEN** the system SHALL report the expired state in the daily report and pause write operations

#### Scenario: Both CLI and Chrome expired
- **WHEN** `boss status --live` returns AUTH_EXPIRED AND Bridge reports Chrome also has no valid session
- **THEN** the system SHALL instruct the user to manually log in at zhipin.com in Chrome

## ADDED Requirements

### Requirement: Resume PII masking
Before any resume data is sent to an external LLM API, the system SHALL replace personally identifiable information fields with placeholders. The fields to mask SHALL include: name, phone, email, wechat, age, and birthday.

#### Scenario: Resume with all PII fields
- **WHEN** a resume contains name="Zhang San", phone="13800138000", email="zhangsan@example.com"
- **THEN** the LLM prompt SHALL contain "[Name]", "[Phone]", "[Email]" respectively

#### Scenario: Resume with partial PII fields
- **WHEN** a resume contains name="Zhang San" but no phone or email
- **THEN** only the name SHALL be replaced with "[Name]" and other fields SHALL remain absent

### Requirement: Chat message generic PII masking
The system SHALL scan chat message text for generic PII patterns (phone numbers, email addresses, wechat IDs) and replace them with placeholders before sending to LLM.

#### Scenario: HR message contains phone number
- **WHEN** chat text contains "call me at 13800138000"
- **THEN** the LLM prompt SHALL contain "call me at [Phone]"

#### Scenario: HR message contains email
- **WHEN** chat text contains "send to hr@company.com"
- **THEN** the LLM prompt SHALL contain "send to [Email]"

### Requirement: Reply unmasking
After the LLM generates a reply draft, the system SHALL restore original PII values from placeholders before presenting the draft to the user or sending.

#### Scenario: Reply draft contains placeholder
- **WHEN** LLM-generated draft contains "你好 [Name]，感谢联系" AND the original name is "Zhang San"
- **THEN** the final draft SHALL contain "你好 Zhang San，感谢联系"

### Requirement: Masking configuration
The system SHALL allow users to configure which fields to mask and whether PII masking is enabled. By default, masking SHALL be enabled.

#### Scenario: User disables masking
- **WHEN** config has privacy.mask_pii: false
- **THEN** data SHALL be sent to LLM without masking with a warning in the daily report

### Requirement: Local model bypass option
The system SHALL support a local model endpoint configuration. When configured, all AI calls SHALL route to the local endpoint instead of the external API, eliminating the need for masking.

#### Scenario: Local model configured
- **WHEN** config privacy.local_model_endpoint is set to a valid URL
- **THEN** all AI calls SHALL use the local endpoint AND PII masking SHALL be optional

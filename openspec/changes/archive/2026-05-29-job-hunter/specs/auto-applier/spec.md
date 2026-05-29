## ADDED Requirements

### Requirement: Quota-limited auto-apply
The system SHALL apply to jobs from the globally ranked list in descending score order until either the user-configured daily quota is reached or the platform returns a rate limit error. Each apply SHALL be executed via `boss apply` through the Bridge channel.

#### Scenario: Normal apply within quota
- **WHEN** daily apply count is 5 AND user quota is 15 AND the next ranked job is eligible
- **THEN** the system SHALL execute `boss apply` for that job

#### Scenario: Quota exhausted
- **WHEN** daily apply count reaches the user-configured daily maximum
- **THEN** the system SHALL stop applying and mark remaining jobs for the next day

#### Scenario: Platform rate limit
- **WHEN** `boss apply` returns error code RATE_LIMITED
- **THEN** the system SHALL stop all applies for the current day and mark the limit as platform-triggered

### Requirement: Inter-apply delay
The system SHALL insert a random delay between consecutive apply operations. The delay range SHALL be configurable.

#### Scenario: Normal apply sequence
- **WHEN** job A has been applied AND delay expires AND daily quota is not exhausted
- **THEN** the system SHALL apply to job B after a random interval within the configured delay range

### Requirement: Same-company limit
The system SHALL NOT apply to more than N jobs from the same company within a 7-day rolling window. The limit N SHALL be configurable.

#### Scenario: Company limit reached
- **WHEN** 2 jobs from "XX Technology" have been applied in the past 7 days AND the limit is 2 AND a third job from "XX Technology" is ranked next
- **THEN** the third job SHALL be skipped with reason "company_limit_reached"

#### Scenario: Company limit not yet reached
- **WHEN** 1 job from "XX Technology" has been applied in the past 7 days AND the limit is 2 AND a second job from "XX Technology" is ranked next
- **THEN** the system SHALL proceed with the apply

### Requirement: Already-applied deduplication
The system SHALL NOT apply to a job that has already been applied to. Deduplication SHALL check both the local apply records and `boss apply` returning ALREADY_APPLIED error.

#### Scenario: Job previously applied
- **WHEN** a job with security_id X and job_id Y exists in local apply records
- **THEN** the system SHALL skip that job

### Requirement: Candidate pool persistence
Jobs that pass L2 scoring but are not applied due to quota limits SHALL persist in the candidate pool and participate in the next day's global ranking. Jobs in the pool older than 7 days SHALL be marked as expired.

#### Scenario: Job carried over to next day
- **WHEN** a scored job with match 82 is not applied today due to quota exhaustion
- **THEN** it SHALL appear in the next day's candidate pool and be ranked against new jobs

#### Scenario: Stale job expiration
- **WHEN** a job has been in the candidate pool with status pending for more than 7 days
- **THEN** it SHALL be marked as expired and excluded from future ranking

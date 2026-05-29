## ADDED Requirements

### Requirement: Cross-preset job collection
The system SHALL execute all configured `boss watch` presets and collect their new items into a single unified list. Duplicate jobs (same security_id + job_id appearing in multiple presets) SHALL be deduplicated, retaining the first preset reference.

#### Scenario: Multiple presets with partial overlap
- **WHEN** preset "golang-gz" returns 15 new items AND preset "backend-gz" returns 10 new items AND 3 items appear in both
- **THEN** the unified list SHALL contain 22 unique items

### Requirement: L1 rule-based coarse filtering
The system SHALL filter all collected jobs by hard constraints before AI scoring. Jobs failing city, minimum salary, education threshold, or company blacklist SHALL be discarded.

#### Scenario: Salary below minimum
- **WHEN** a job's salary maximum is below the user's configured minimum salary
- **THEN** the job SHALL be filtered out and excluded from AI scoring

#### Scenario: Company in blacklist
- **WHEN** a job's company matches an entry in the user's configured company blacklist
- **THEN** the job SHALL be filtered out and excluded from AI scoring

#### Scenario: City mismatch
- **WHEN** a job's city does not match any of the user's configured target cities
- **THEN** the job SHALL be filtered out

### Requirement: L2 AI semantic scoring
For each job passing L1 filtering, the system SHALL fetch the full job detail via `boss detail`, then invoke `boss ai analyze-jd` with the user's resume to obtain a match score. The system SHALL cache fetched details locally to avoid redundant API calls.

#### Scenario: Successful AI scoring
- **WHEN** a job passes L1 filtering AND `boss detail` returns the full JD AND `boss ai analyze-jd` returns a match score
- **THEN** the job SHALL be assigned a match score (0-100) and proceed to global ranking

#### Scenario: Detail fetch fails
- **WHEN** `boss detail` returns an error for a job
- **THEN** the job SHALL be marked as skipped with reason "detail_fetch_failed" and excluded from current ranking

#### Scenario: AI scoring fails
- **WHEN** `boss ai analyze-jd` returns an error or cannot produce a score
- **THEN** the job SHALL be marked with a fallback score based on L1 rule matching and included in ranking with a degraded confidence flag

### Requirement: Global ranking with freshness and activity bonuses
The system SHALL sort all scored jobs globally by a final score that combines AI match score, freshness bonus (recently posted jobs get a boost), and boss activity bonus (recently active recruiters get a boost). Company preference bonuses from user config SHALL also be applied.

#### Scenario: Equal match score with freshness difference
- **WHEN** Job A (match 85, posted today) and Job B (match 85, posted 10 days ago) compete for ranking
- **THEN** Job A SHALL rank above Job B due to freshness bonus

#### Scenario: Boss inactivity penalty
- **WHEN** a job's recruiter has been inactive for over 30 days
- **THEN** the job SHALL receive a negative activity bonus and rank lower

#### Scenario: Whitelist company boost
- **WHEN** a job's company is in the user's configured company whitelist
- **THEN** the job SHALL receive a positive preference bonus and rank higher

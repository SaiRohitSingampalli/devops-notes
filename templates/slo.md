# Service-level objective — User journey

**Service/team:** Identify ownership.  
**Users and critical journey:** Describe the useful result.  
**Review date and decision owner:** Assign both.

## Measurement specification

| Field | Definition |
|---|---|
| Eligible events | Exact inclusion and exclusion rules |
| Good events | Success, correctness and/or latency condition |
| Measurement point | Client, gateway, service, job completion, or other |
| Window | Rolling or calendar, duration and timezone |
| Target | Numeric objective with business rationale |
| Missing data | Distinguish unavailable telemetry, zero traffic, and zero errors |
| Query | Versioned query with metric names and label scope |
| Bias/limitations | Sampling, coverage, synthetic traffic, excluded cohorts |

## Budget and response

Define the budget formula, fast/slow consumption signals, minimum evidence, paging/ticket routes, and runbook. Explain allowed work when the budget is exhausted and who can approve exceptions.

## Validation

Show known-good, known-bad, no-traffic, and missing-telemetry cases. Check that a failing critical cohort cannot disappear inside an aggregate. Link the dashboard and test results.

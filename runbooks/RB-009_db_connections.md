# RB-009: Database Connection Limit
**Alert type:** db_connections | **Service:** database

## Symptoms
Active connections near the configured maximum. Applications report "too many connections" errors.

## Likely causes
- Connection leak in the application (connections not closed)
- Slow queries holding connections open
- Connection pool configured too large

## Diagnosis
1. List active sessions and group by application and state.
2. Look for long-running or idle-in-transaction sessions.
3. Identify the slowest current queries.

## Resolution
- Terminate idle sessions held open for a long time (with DBA approval).
- Restart the application causing a connection leak.
- Tune pool size and query performance.

## Escalation
DBA team must approve terminating sessions on production databases.

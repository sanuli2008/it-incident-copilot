# RB-012: Transaction Log Backup Failure
**Alert type:** backup_failed | **Service:** database

## Symptoms
Transaction log backups failing, often followed by database disk growth (see RB-004).

## Likely causes
- Backup path unavailable
- Job disabled after maintenance

## Diagnosis
1. Check the job history for the log backup job.
2. Confirm the backup path is reachable from the database server.

## Resolution
- Restore access to the backup path and re-enable the job.
- Run a manual log backup and confirm log space is released.

## Escalation
Inform the DBA team; data loss risk increases the longer log backups fail.

# RB-011: Backup Job Failed
**Alert type:** backup_failed | **Service:** backup

## Symptoms
One or more scheduled backup jobs reported failure.

## Likely causes
- Backup target storage is full
- Credentials for the backup agent expired
- Network interruption during the backup window

## Diagnosis
1. Open the backup console and read the error for each failed job.
2. Check free space on the backup target.
3. Check whether the failures share a common server or time.

## Resolution
- Free space or extend backup storage.
- Update expired credentials.
- Re-run the failed job manually once fixed and confirm success.

## Escalation
Two consecutive failed backups of a production database must be escalated, because recovery is at risk.

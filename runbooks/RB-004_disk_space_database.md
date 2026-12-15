# RB-004: Disk Space Critical - Database Growth
**Alert type:** disk_space | **Service:** storage / database

## Symptoms
Steady disk growth on a database server data volume over days or weeks.

## Likely causes
- Tables growing faster than expected
- Transaction logs not being truncated because backups are failing
- Temporary tables left after large queries

## Diagnosis
1. Identify the largest databases and tables.
2. Check whether the last transaction log backup succeeded (see RB-012).
3. Review growth trend for the past 30 days.

## Resolution
- Fix backup jobs so transaction logs can be truncated.
- Archive old data according to retention policy.
- Request a disk extension if growth is genuine.

## Escalation
Engage the DBA team for any action on database files. Do not delete database files manually.

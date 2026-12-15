# RB-003: Disk Space Critical - Log Growth
**Alert type:** disk_space | **Service:** storage

## Symptoms
Disk usage above 90% on a partition, usually /var or /var/log. Applications may fail to write files.

## Likely causes
- Log rotation not running or misconfigured
- Debug logging left enabled
- Old archives or core dumps not cleaned up

## Diagnosis
1. Run `df -h` to find the full partition.
2. Run `du -sh /var/log/* | sort -h | tail` to find the largest items.
3. Check that logrotate ran: `cat /var/lib/logrotate/status`.

## Resolution
- Compress or remove rotated logs older than the retention period.
- Turn off debug logging and fix the logrotate configuration.
- Never delete a log file that a running process still writes to; truncate it instead.

## Escalation
If usage is above 98% on a production database or application host, treat as P1 and escalate immediately.

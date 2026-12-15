# RB-001: High CPU - Runaway Process
**Alert type:** high_cpu | **Service:** web-app

## Symptoms
CPU usage above 90% for more than 10 minutes. Web pages load slowly or time out. A single process often dominates CPU.

## Likely causes
- A stuck or looping application process
- A scheduled job (cron) running at the wrong time
- A memory leak causing heavy garbage collection

## Diagnosis
1. Log in to the host and run `top` or `htop`, sorting by CPU.
2. Note the PID and command of the top process.
3. Check whether a cron job started recently: `grep CRON /var/log/syslog | tail`.
4. Check application logs for repeated errors or retry loops.

## Resolution
- If an application worker is stuck, restart the application service gracefully.
- If a cron job is responsible, stop it and reschedule it outside business hours.
- Only kill a process with `kill -9` if a graceful stop fails.

## Escalation
If CPU stays above 90% for 30 minutes after restart on a production host, escalate to the application team (P1 for prod).

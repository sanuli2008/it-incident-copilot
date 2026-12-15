# RB-005: Memory Pressure
**Alert type:** memory_pressure | **Service:** app-server

## Symptoms
Memory usage above 90%, heavy swap usage, slow responses, possible out-of-memory (OOM) kills.

## Likely causes
- Memory leak in an application
- Too many worker processes configured
- Large cache settings

## Diagnosis
1. Run `free -m` and check swap usage.
2. Find the largest processes with `ps aux --sort=-%mem | head`.
3. Check for OOM events: `dmesg | grep -i oom`.
4. Check whether memory has grown steadily since the last restart (leak pattern).

## Resolution
- Restart the leaking service as a short-term fix and raise a defect with the developers.
- Reduce worker count or cache size if over-configured.

## Escalation
Repeated OOM kills on production within 24 hours require escalation to the application team.

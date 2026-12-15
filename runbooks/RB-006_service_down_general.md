# RB-006: Service Down - API Unreachable
**Alert type:** service_down | **Service:** api

## Symptoms
Health check fails, API returns 5xx errors or does not respond. Uptime drops sharply.

## Likely causes
- Application process crashed
- Dependency failure (database, cache, external API)
- Expired certificate or wrong configuration

## Diagnosis
1. Check service status: `systemctl status <service>`.
2. Read the last 100 lines of the application log for the crash reason.
3. Test dependencies: database connection, cache, DNS resolution.

## Resolution
- Restart the service if it crashed and dependencies are healthy.
- If a dependency is down, follow that dependency's runbook first.

## Escalation
Production API down is always P1. Notify the incident manager and service owner within 15 minutes.

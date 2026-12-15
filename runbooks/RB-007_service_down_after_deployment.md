# RB-007: Service Down After Deployment
**Alert type:** service_down | **Service:** api

## Symptoms
Service fails shortly after a new release was deployed.

## Likely causes
- Bug in the new release
- Missing configuration or environment variable
- Database migration not applied

## Diagnosis
1. Check the deployment log for the release time and version.
2. Compare the failure start time with the deployment time.
3. Look for configuration or migration errors in the application log.

## Resolution
- Roll back to the previous stable version first; investigate afterwards.
- Apply missing configuration or migration if the fix is clear and low risk.

## Escalation
Inform the release owner. A failed production release requires a post-incident review.

# RB-010: SSL Certificate Expiry
**Alert type:** ssl_expiry | **Service:** security

## Symptoms
Certificate will expire within 14 days (warning) or 3 days (critical). Expired certificates cause browser errors and failed API calls.

## Likely causes
- Automatic renewal failed
- Certificate managed manually and forgotten

## Diagnosis
1. Check the expiry date: `openssl s_client -connect <host>:443 | openssl x509 -noout -dates`.
2. Check the renewal job logs, if auto-renewal is used.

## Resolution
- Renew the certificate and install it on all servers and load balancers that use it.
- Reload the web server and verify the new expiry date.
- Fix the auto-renewal job to prevent repeat alerts.

## Escalation
If a production certificate expires in under 24 hours and renewal is blocked, escalate to the security team as P1.

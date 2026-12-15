# RB-008: High Network Latency
**Alert type:** network_latency | **Service:** network

## Symptoms
Response times above 500 ms between servers or to users, packet loss, timeouts.

## Likely causes
- Saturated network link
- Faulty switch port or cable
- DNS resolution delays
- ISP issue

## Diagnosis
1. Run `ping` and `traceroute`/`mtr` to the affected destination to find where delay starts.
2. Check bandwidth usage on the link.
3. Test DNS: `nslookup <hostname>` and measure response time.

## Resolution
- Move or limit large transfers (backups, replication) that saturate the link.
- Switch to a backup link if available.
- Raise a ticket with the ISP if the delay is outside the internal network.

## Escalation
Escalate to the network team if latency affects production users for more than 20 minutes.

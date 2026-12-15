# RB-002: High CPU - Traffic Spike
**Alert type:** high_cpu | **Service:** web-app

## Symptoms
CPU high across several web servers at the same time, together with a rise in request rate.

## Likely causes
- Genuine peak traffic (promotions, month-end, payroll days)
- Bot or crawler traffic
- A load balancer sending all traffic to too few servers

## Diagnosis
1. Compare request rate in the web server access logs with the normal baseline.
2. Check the top client IPs; many requests from one IP suggest bots.
3. Confirm all servers in the pool are healthy in the load balancer.

## Resolution
- Add capacity (scale out) if traffic is genuine.
- Rate-limit or block abusive IPs.
- Return unhealthy servers to the pool after fixing them.

## Escalation
Inform the service owner if customer-facing response time exceeds 3 seconds for more than 15 minutes.

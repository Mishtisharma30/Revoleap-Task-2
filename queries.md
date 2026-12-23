# Commands used in the runbook

Untested against AWS.

## Log query (CloudWatch Logs Insights, field names assumed)

```
filter event="partner_call" | stats count(*) as n by notification_id | sort n desc | limit 20
```

## Limit the SQS trigger (needs on-call approval)

```
aws lambda update-event-source-mapping --uuid <UUID> --scaling-config MaximumConcurrency=30
```

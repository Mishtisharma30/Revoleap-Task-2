# Flow diagrams

Dashed lines and "(assumed)" mark unverified parts.

## Current: the retry loop

```mermaid
flowchart LR
    U[Orders] --> Q[SQS queue] --> L["Lambda<br/>100 workers"] --> P["Partner API<br/>limit 50 per second"]
    P -->|429 too many requests| L
    L -->|"immediately sends a new copy, returns success"| Q
    Q -.->|"path unverified (assumed)"| D[(Dead-letter queue: 61)]
```

## Proposed: wait, retry, then park

```mermaid
flowchart TB
    Q[SQS queue] --> L["Lambda<br/>capped concurrency"]
    L <-->|"claim and mark sent (assumed)"| I[(DynamoDB duplicate record)]
    L --> R["Rate limit 45 per second (assumed)"] --> P[Partner API]
    P -->|success| OK[Delete message]
    P -->|429| B["Delay with backoff<br/>same message"]
    B --> Q
    Q -->|after 8 receives| D[(Dead-letter queue)]
    D --> C{Inspected and safe?}
    C -->|yes, slow replay| Q
    C -->|no| H[Hold or drop with reason]
```

## Alerts to the on-call engineer

```mermaid
flowchart LR
    M["SQS and Lambda metrics,<br/>429 count from logs"] --> A[CloudWatch alarms] --> S[SNS] --> G["Paging tool (assumed)"] --> O[On-call engineer]
    O --> R[Runbook]
```

# Runbook: delayed delivery notifications

**Page** the notifications on-call, then service owner and partner support. A shadow advises; the on-call acts. **Proposed, not run on AWS.** [Diagrams](diagram.md)

## 1. Evidence

- **Observed at 14:20:** 35 arrive/s, 21 sent/s, 68 429s/s (about 89 attempts/s; limit 50). Oldest 530 s (target <120), rising about 24 s/min. Backlog grows 14/s, roughly **27,000** (interpolated; verify). DLQ 61, not inspected. Lambda errors near zero; repeats within seconds.
- **Hypothesis:** 100 workers exceed the limit; immediate re-sends sustain it and report success.
- **Assumed:** arrivals exclude re-sent copies; one message per invocation. 30/s with 20 workers at 13:55 conflicts with 1 s each, so check batch size and duration. Copies reset SQS age, so true delay may be worse.
- **Disproof check 1:** 429s continue with attempts ≤50/s → look for shared quota or partner fault.
- **Disproof check 2:** few repeated IDs → retry loop is not the cause. [log query](queries.md).

## 2. First 15 minutes

| Min | Action (approver) |
|---|---|
| 0–2 | Declare, page, stop rollouts |
| 2–5 | Record settings; run both checks |
| 5–7 | Set SQS trigger **maximum concurrency to 30** (on-call) |
| 7–10 | Confirm attempts ≤50/s and 429s falling |
| 10–15 | If healthy, step to 40, then 45 (on-call). Tell support; plan code fix (deploy: owner) |

[Command](queries.md). Reverse by restoring the recorded value. Do not throttle with reserved concurrency (can push messages to DLQ). Disable or replay only with owner approval; never purge.

**20 workers would not drain:** at most 20/s against 35 arriving (+15/s); even 30/s falls short. At 45, about 10/s drains: about 45 minutes.

## 3. Fix and replay

- **Retries:** no copies. Use partial batch failure; delay 30, 60, 120, 240 s (max 900) with jitter, respect `Retry-After`; limit calls to 45/s; DLQ after 8 receives.
- **Duplicates:** key on order + event, not SQS ID. DynamoDB conditional write with expiring lease; mark sent after success. Pass the key to the partner if supported; after a timeout, check before resending.
- **DLQ:** check retention; sample without deleting; group as 429, bad data, already sent or stale. Replay only after cause fixed, duplicate protection live and queue healthy: 5 first, then 2/s.

## 4. Watch and close

**Dashboard:** arrivals, sends, attempts, 429s, oldest age, backlog, DLQ, concurrency, duration, throttles.

| Alert (CloudWatch → SNS → pager) | Action |
|---|---|
| Oldest >90 s for 3 min | Check send rate and 429s |
| 429s >5% of attempts for 3 min | Lower concurrency; call partner |

**Recovered when, for 15 min:** oldest <120 s (also from original event time), 429s <1%, attempts ≤45/s, backlog <100, no new DLQ messages. Each DLQ message is sent or dropped with a recorded reason.

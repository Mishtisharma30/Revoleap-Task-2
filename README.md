# Task 2: Recovering a delayed delivery queue

## The problem in plain words

A shop sends "your delivery is on the way" messages through another company (the partner). Messages wait in a line (a queue) until a worker sends them. The partner accepts at most **50 per second**.

At 14:00 the number of workers went from 20 to 100. They now knock too often, the partner says "too busy" (error 429), and the program **immediately tries again**. The line keeps growing and customers get messages late.

> **Status:** a plan for an exercise. Nothing was run on AWS. The charts use the numbers given in the task.

## What the numbers show

![Oldest message age](images/oldest-age.png)
![Arrivals and sends](images/arrivals-vs-sent.png)
![Partner rejections](images/rejections.png)

At 14:20 only 21 messages are sent each second while 35 arrive. Roughly 27,000 are estimated to be waiting.

## What goes wrong today

![Current flow](images/current-flow.png)

The program treats "too busy" as success and adds a new copy to the line. So no error shows up, but the same message is tried again and again.

## What to do first

1. Call the on-call engineer.
2. With their approval, limit the workers to 30, then raise slowly to 45 if rejections stop.
3. Do **not** delete the queue.

Going back to 20 workers will not clear the line, because 20 is fewer than the 35 messages arriving each second.

## The lasting fix

![Proposed flow](images/proposed-flow.png)

- Wait longer after each failed try.
- Remember what was already sent, so nobody gets the same message twice.
- After 8 tries, put the message aside in a second line (the dead-letter queue) and check it before sending again.

## How the team finds out

![Alert flow](images/alert-flow.png)

## Try the demo

It needs only Python, with no AWS account. From this folder:

```
python demo/demo.py
```

It shows duplicate protection, the retry delays and whether different worker counts can clear the queue. It is a simple illustration with made-up data, not a test of the real system.

Output from a run on Windows:

![Demo output](images/demo-output.png)

The worker results assume one message per worker per second and no rejections. Starting at 30 is meant to stop the rejections first; the line only shrinks once the limit is raised to 40 or 45.

## Files

| File | Contents |
|---|---|
| [runbook.md](runbook.md) | Step-by-step incident guide: evidence, first 15 minutes, fix, alerts, recovery |
| [queries.md](queries.md) | Log query and AWS command |
| [diagram.md](diagram.md) | Current flow, proposed flow and alerts |
| [demo/demo.py](demo/demo.py) | Small laptop demo |
| `images/` | Diagrams and charts |

## Words used

| Word | Meaning |
|---|---|
| SQS | Amazon's queue service |
| Lambda | Runs the program that sends each message |
| 429 | "Too many requests" |
| DLQ | Dead-letter queue: where repeatedly failing messages are kept |
| Concurrency | How many workers run at once |

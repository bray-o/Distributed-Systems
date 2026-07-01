# DeadLetter

**Dead Letter Queue Manager**

Captures failed messages from RabbitMQ or Kafka, provides a dashboard for inspection, retry with backoff, or manual discard. Prevents silent message loss in event-driven architectures.

## Why DeadLetter

Messages fail. Malformed payloads. Downstream outages. Timeouts. If you don't capture these failures, they disappear silently — and customers notice before you do. DeadLetter makes every failure visible and actionable.

## Features

- Captures failed messages with full payload and error context
- Dashboard sorted by age — oldest failures first
- Retry with configurable exponential backoff
- Bulk retry by pattern
- Manual discard with audit trail
- RabbitMQ and Kafka support

Built with Python, FastAPI, React, and RabbitMQ.

---

**Brian Ogolla Oduor** — Backend Engineer & Systems Architect at MwendaSoft

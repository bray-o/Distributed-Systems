# RequestFlow

**Distributed Rate Limiting for Microservices**

A distributed rate limiter implementing token bucket, sliding window, and leaky bucket algorithms. Deployable as a sidecar container. Built for microservices that need consistent, fair rate limiting across instances.

## Why RequestFlow

Single-server rate limiters break when you have multiple instances. A client can split requests across servers and bypass limits entirely. RequestFlow uses Redis as shared state so all instances see the same counters.

## Algorithms

- **Token Bucket** — Allows bursts above steady rate
- **Sliding Window** — Smooth, precise limiting
- **Leaky Bucket** — Constant processing rate

## Quick Start

```yaml
# docker-compose.yml
services:
  api:
    image: myapp
  requestflow:
    image: bray-o/requestflow
    environment:
      - REDIS_URL=redis://redis:6379
      - RATE_LIMIT=100
      - ALGORITHM=sliding_window

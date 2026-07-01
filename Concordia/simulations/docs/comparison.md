# Raft vs Paxos vs Gossip — When to Use Which

## Raft

**How it works:** Elect a leader. Leader decides everything. Followers replicate.

**Strengths:**
- Designed for understandability
- Clear separation of concerns (leader election, log replication, safety are independent)
- Widely implemented (etcd, Consul, TiKV, CockroachDB)

**Weaknesses:**
- Leader is a bottleneck for writes
- Leader failure causes brief unavailability during election
- All writes must go through the leader

**Use Raft when:** You need strong consistency and you can accept a single write leader. Ideal for configuration stores, metadata management, and small databases.

---

## Paxos

**How it works:** Any node can propose. Two-phase protocol (prepare, accept). Majority of acceptors must agree.

**Strengths:**
- No single leader bottleneck (in theory)
- More flexible than Raft
- Proven correct for decades

**Weaknesses:**
- Notoriously difficult to understand and implement
- Two phases make it slower than Raft for simple operations
- Can get stuck if proposers keep interrupting each other

**Use Paxos when:** You need the theoretical gold standard of consensus and you have the expertise to implement it correctly. Google's Chubby and Spanner use Paxos variants.

---

## Gossip

**How it works:** Nodes randomly share information with peers. Exponential spread. Eventual consistency.

**Strengths:**
- Extremely scalable — O(log n) rounds to reach all nodes
- No leader — no single point of failure or bottleneck
- Naturally resilient to failures and partitions
- Simple to implement

**Weaknesses:**
- Eventual consistency only — no guarantee of when a message reaches everyone
- Can flood the network if not controlled
- No strong ordering guarantees

**Use Gossip when:** You need to spread information across a large cluster and eventual consistency is acceptable. Ideal for cluster membership, health checking, and configuration propagation.

---

## Quick Comparison

| Property | Raft | Paxos | Gossip |
|----------|------|-------|--------|
| Leader | Yes (elected) | No (can use distinguished proposer) | No |
| Consistency | Strong | Strong | Eventual |
| Speed | Fast (single leader) | Slower (two phases) | O(log n) rounds |
| Complexity | Moderate | High | Low |
| Scalability | Moderate | Moderate | Excellent |
| Fault Tolerance | Majority must be alive | Majority must be alive | Any number can fail |
| Real-World Uses | etcd, Consul, TiKV | Chubby, Spanner | Cassandra, Bitcoin, Consul (Serf) |
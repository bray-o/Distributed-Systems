# Gossip — Spreading Information Without a Leader

## The Problem Gossip Solves

How do you spread information through a large system without a central coordinator? If you have 10,000 nodes that need to know about a configuration change, you can't have a leader tell each one individually — that's too slow and the leader becomes a bottleneck.

Gossip protocols solve this by having nodes randomly share what they know. It's like how a rumor spreads through a school — one person tells two friends, those two each tell two more, and soon everyone knows.

## How Gossip Works

There's no leader. No elections. No voting. Every node periodically picks a few random peers and shares everything it knows. When a node receives gossip, it merges the new information with its own knowledge and shares it in its next round.

**Key Properties:**

- **Exponential spread:** One message reaches all nodes in O(log n) rounds. For 10,000 nodes, that's about 14 rounds.
- **Fault tolerance:** If some nodes crash, the remaining nodes continue spreading. The message still reaches everyone alive.
- **Eventual consistency:** Every node eventually learns every message. There's no guarantee of when — just that it will happen.

## What to Watch in the Simulation

- A new message is injected automatically every 300 frames, or press N
- The originating node flashes yellow when it first receives a message
- Watch the message spread exponentially — first one node, then two, then four, then eight
- Click nodes to crash them — the message routes around the failures
- Press P to partition the network — messages spread within each partition but not across until you heal it

## Key Insights

- Gossip is probabilistic, not deterministic. There's no guarantee of exactly when a message reaches everyone — just that it eventually will.
- The fanout (how many peers each node gossips with) controls the speed of spread. Fanout of 2 means O(log₂ n) rounds.
- Gossip is extremely resilient. Even if half the nodes crash, the remaining nodes still spread information among themselves.
- In practice, gossip protocols add mechanisms to detect when a message has reached "enough" nodes and stop spreading — otherwise the network is flooded forever.

## Real-World Uses

- **Cassandra** uses gossip for cluster membership and failure detection
- **Bitcoin** uses gossip to spread transactions and blocks across the peer-to-peer network
- **Consul** uses a gossip protocol (Serf) for membership and health checking
- **Redis Cluster** uses gossip to share cluster topology

## Further Reading

- [Epidemic Algorithms for Replicated Database Maintenance](http://bitsavers.trailing-edge.com/pdf/xerox/parc/techReports/CSL-89-1_Epidemic_Algorithms_for_Replicated_Database_Maintenance.pdf) — Demers et al.
- [The Promise and Peril of Gossip Protocols](https://cacm.acm.org/research/gossip-protocols/)

# Concordia

**Visualizing How Distributed Systems Agree**

Concordia is a collection of interactive simulations that teach distributed consensus algorithms through visualization. Watch Raft elect leaders, Paxos coordinate proposals, and Gossip spread information — then click to crash nodes, add delays, and partition the network to see how each algorithm responds.

---

## Why Concordia

Consensus algorithms are notoriously hard to understand from papers alone. Concordia lets you watch them run, break them, and see them recover. Each simulation is paired with a detailed explanation that connects what you saw to why it works.

Concordia is Latin for harmony or agreement — what distributed consensus achieves.

---

## Quick Start

```bash
pip install -r requirements.txt
python simulations/raft/raft.py
```

Click on nodes to crash them. Watch elections happen. Read the accompanying .md file for the full explanation.

---

Algorithms Included

· Raft — Leader election, log replication, safety. The most widely used consensus algorithm.
· Paxos — The original. Harder to understand, historically foundational.
· Gossip — Probabilistic spreading. No leader. Used by Cassandra, Riak, Bitcoin.

---

Requirements

· Python 3
· Pygame (pip install pygame)

---

The Philosophy

Reading a paper about Raft is one thing. Watching a leader election happen in real time, with animated messages and colored nodes responding to failures you create with a click — that's something else.

---

Built by Brian Ogolla Oduor — Backend Engineer & Systems Architect at MwendaSoft

---

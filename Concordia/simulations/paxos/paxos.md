# Paxos — The Original Consensus Algorithm

## The Problem Paxos Solves

Multiple nodes need to agree on a single value. Any node can propose. Some nodes may crash. Messages may be delayed or lost. Despite all this, the system must eventually agree on one value — and never change its mind.

Paxos was the first algorithm to solve this problem. Leslie Lamport described it in 1989 using a fictional parliament on the Greek island of Paxos. The paper was initially rejected because reviewers found it too confusing. They were right — Paxos is genuinely hard to understand.

## How Paxos Works

Paxos has three roles. A single node can play all three:

**Proposers** suggest values. They initiate the protocol by sending prepare requests.

**Acceptors** vote on proposals. They promise to consider proposals with high enough numbers and accept values when asked. A value is chosen when a majority of acceptors accept it.

**Learners** learn the chosen value. In this simulation, every node is also a learner.

**Phase 1 — Prepare:**
A proposer picks a unique proposal number and sends a prepare request to all acceptors. Each acceptor checks if the proposal number is the highest it has seen. If so, it promises not to accept any proposal with a lower number and tells the proposer about any value it has already accepted.

**Phase 2 — Accept:**
If the proposer gets promises from a majority, it sends an accept request with its proposed value. If it learned about a previously accepted value during Phase 1, it must use that value instead — this is how Paxos ensures consistency. Acceptors accept the value if they haven't promised a higher proposal number.

**Chosen:**
When a majority of acceptors have accepted the same value, it is chosen. The proposer broadcasts this to all learners.

## What to Watch in the Simulation

- Press N to start a new proposal from a random node
- The proposer sends prepare requests (yellow messages)
- Acceptors respond with promises (blue messages)
- If enough promises, the proposer sends accept requests
- When a majority accepts, the value is chosen and appears in the log panel
- Click nodes to crash them — watch how the protocol handles missing acceptors

## Key Insights

- Paxos has no leader. Any node can propose at any time.
- Proposal numbers must be unique and increasing.
- The protocol can get stuck if two proposers keep interrupting each other with higher numbers. In practice, systems elect a distinguished proposer (like Raft's leader) to avoid this.
- Paxos guarantees safety (no two different values are ever chosen) but not liveness (it might never finish if messages keep getting lost).
- Raft was invented because Paxos is so hard to understand and implement correctly.

## Further Reading

- [Paxos Made Simple](https://lamport.azurewebsites.net/pubs/paxos-simple.pdf) — Leslie Lamport
- [Paxos Made Moderately Complex](http://paxos.systems/) — Interactive explanation
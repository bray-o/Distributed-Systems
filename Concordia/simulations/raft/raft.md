# Raft — Consensus Through Leadership

## The Problem Raft Solves

Multiple servers need to agree on a sequence of operations. If a client deposits money, every server must record that deposit in the same order. If servers disagree, the account balance becomes inconsistent.

Raft solves this by electing a leader. The leader accepts all client requests, organizes them into a log, and replicates that log to followers. When the leader crashes, a new election chooses a new leader. The log survives leadership changes.

## How Raft Works

**Leader Election:**
Every node starts as a follower. Each follower has a randomized election timeout (150-300ms in this simulation). If a follower doesn't hear from a leader before its timeout expires, it becomes a candidate, increments its term number, and requests votes from all other nodes. If it gets votes from a majority, it becomes the leader.

Timeouts are randomized to prevent split votes — if all nodes timed out simultaneously, they'd all become candidates and no one would get a majority.

**Log Replication:**
The leader receives client requests, appends them to its own log, and sends AppendEntries messages to all followers. When a majority of followers have acknowledged the entry, the leader commits it. Committed entries are permanent — they survive leader changes.

**Safety:**
Raft guarantees that once an entry is committed, no future leader will overwrite it. This is enforced by the election process — a candidate can only win an election if its log is at least as up-to-date as the majority of the cluster.

## What to Watch in the Simulation

- **Node colors:** Gold = Leader, Orange = Candidate, Blue = Follower, Gray = Crashed
- **Yellow messages:** Vote requests during elections
- **Blue messages:** Log replication (AppendEntries)
- **Leader crashes:** Click the gold node. Watch followers time out, an election begin, and a new leader emerge
- **Split votes:** Sometimes two candidates run simultaneously and neither wins. Watch them time out and try again
- **Log panel:** Right side of the screen shows each node's committed log entries

## Key Insights

- The leader handles all client traffic. Followers are passive.
- Elections are fast — typically resolved within a few hundred milliseconds.
- Randomized timeouts are the key to preventing split votes.
- The system makes progress as long as a majority of nodes are alive.
- If the network partitions, the side with the majority elects a leader and continues. The minority side cannot elect a leader.

## Further Reading

- [The Raft Paper](https://raft.github.io/raft.pdf) — Diego Ongaro and John Ousterhout
- [Raft Website](https://raft.github.io/) — Interactive visualization
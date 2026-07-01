# What Is Consensus?

## The Dinner Problem

Five friends want to decide where to eat. No one is the boss. Everyone has to agree. They're texting each other, but some texts are delayed, some get lost, and one friend fell asleep.

How do they agree on a restaurant?

## The Computer Version

Replace the five friends with five servers. Replace "where to eat" with "what's the balance of this bank account" or "what's the next entry in this database log."

The servers communicate over a network. Messages get delayed. Servers crash. The network splits — some servers can't reach others. Despite all this, they have to agree on one correct answer.

This is the consensus problem.

## Why It Matters

- **Databases:** Every replica must agree on the order of writes. Otherwise, two replicas could show different account balances.
- **Distributed Locks:** Only one server should hold a lock at a time. Consensus ensures no two servers think they both hold the lock.
- **Configuration Management:** When a cluster adds or removes servers, everyone must agree on the new configuration.
- **Blockchain:** Every node must agree on which transactions happened and in what order.

## The Three Algorithms in Concordia

| Algorithm | Approach | Best For |
|-----------|----------|----------|
| **Raft** | Elects a leader. Leader decides, followers replicate. | Systems where you can have a single leader (databases, configuration stores) |
| **Paxos** | Any node can propose. Acceptors vote. Majority wins. | Systems where you can't rely on a stable leader |
| **Gossip** | Nodes randomly share information. Exponential spread. | Large-scale systems where eventual consistency is acceptable (cluster membership, health checking) |

## What Makes Consensus Hard

- **No global clock:** Servers can't just "look at the time" to decide who goes first
- **Unreliable network:** Messages get delayed, duplicated, reordered, or lost
- **Server crashes:** A server can fail at any point in the protocol
- **Network partitions:** Half the servers might be cut off from the other half

The algorithms in Concordia handle all of these. The simulations let you see how.
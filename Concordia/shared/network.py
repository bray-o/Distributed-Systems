"""
Concordia — Simulated Network
Handles message passing with configurable delays, drops, and partitions.
"""

import random
from collections import deque


class Message:
    """A single message between nodes."""
    
    def __init__(self, from_id, to_id, msg_type, data=None):
        self.from_id = from_id
        self.to_id = to_id
        self.msg_type = msg_type
        self.data = data or {}
        self.delay = 0  # Frames until delivery
        self.arrived = False


class Network:
    """Simulated network connecting all nodes."""
    
    def __init__(self):
        self.nodes = {}
        self.messages = deque()
        self.in_flight = []  # Messages currently visible (for animation)
        
        # Network conditions
        self.base_latency = 1    # Base frames of delay
        self.jitter = 2          # Random additional delay
        self.drop_rate = 0.0     # Probability of dropping a message (0-1)
        self.partitioned = False
        self.partition_group = set()  # Nodes in the first partition group
        
    def add_node(self, node):
        """Register a node on the network."""
        self.nodes[node.node_id] = node
        
    def send(self, from_id, to_id, msg_type, data=None):
        """Send a message from one node to another."""
        if random.random() < self.drop_rate:
            return  # Message dropped
        
        msg = Message(from_id, to_id, msg_type, data)
        
        # Check for network partition
        if self.partitioned:
            from_in_group = from_id in self.partition_group
            to_in_group = to_id in self.partition_group
            if from_in_group != to_in_group:
                return  # Message blocked by partition
        
        # Add latency
        msg.delay = self.base_latency + random.randint(0, self.jitter)
        self.messages.append(msg)
        
    def broadcast(self, from_id, msg_type, data=None):
        """Send a message to all other nodes."""
        for node_id in self.nodes:
            if node_id != from_id:
                self.send(from_id, node_id, msg_type, data)
                
    def update(self):
        """Process one frame of message delivery."""
        self.in_flight.clear()
        
        delivered = []
        remaining = deque()
        
        for msg in self.messages:
            msg.delay -= 1
            if msg.delay <= 0:
                msg.arrived = True
                delivered.append(msg)
            else:
                remaining.append(msg)
                self.in_flight.append(msg)
        
        self.messages = remaining
        return delivered
        
    def set_latency(self, base, jitter=0):
        """Configure network latency."""
        self.base_latency = base
        self.jitter = jitter
        
    def set_drop_rate(self, rate):
        """Set probability of dropping messages (0.0 to 1.0)."""
        self.drop_rate = max(0.0, min(1.0, rate))
        
    def enable_partition(self, group_a):
        """Partition the network. group_a can only talk to group_a."""
        self.partitioned = True
        self.partition_group = set(group_a)
        
    def disable_partition(self):
        """Heal the network partition."""
        self.partitioned = False
        self.partition_group.clear()
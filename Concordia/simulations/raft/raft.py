"""
Concordia — Raft Consensus Simulation

Raft is a consensus algorithm designed for understandability.
It elects a leader, replicates a log, and ensures safety even
when nodes crash and recover.

This simulation shows:
- Leader election (watch followers become candidates, request votes)
- Log replication (leader receives entries, replicates to followers)
- Crash recovery (click a node to crash it, watch the system heal)
- Network partitions (press P to split the network)
- Term tracking (each election increments the term number)

How to interact:
- Click a node to crash or recover it
- Press P to toggle network partition
- Press D/F to increase/decrease message drop rate
- Press K/L to decrease/increase network latency
- Press UP/DOWN to change simulation speed
- Press SPACE to pause
- Press R to reset
"""

import sys
import os
import random
import math
import time

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from shared.node import Node, NodeState
from shared.network import Network
from shared.visualizer import Visualizer


class RaftNode(Node):
    """A node running the Raft consensus algorithm."""
    
    def __init__(self, node_id, x, y, total_nodes):
        super().__init__(node_id, x, y)
        self.total_nodes = total_nodes
        
        # Raft-specific state
        self.current_term = 0
        self.voted_for = None
        self.votes_received = set()
        self.vote_count = 0
        
        # Leader state
        self.next_index = {}
        self.match_index = {}
        
        # Election timeout (randomized to prevent split votes)
        self.election_timeout = random.randint(150, 300)
        self.election_timer = 0
        
        # Heartbeat
        self.heartbeat_interval = 50
        self.heartbeat_timer = 0
        
        # Messages received this frame
        self.inbox = []
        
    def crash(self):
        super().crash()
        self.votes_received.clear()
        self.vote_count = 0
        self.election_timer = 0
        
    def recover(self):
        super().recover()
        self.state = NodeState.FOLLOWER
        self.election_timeout = random.randint(150, 300)
        self.election_timer = 0
        self.voted_for = None
        
    def start_election(self):
        """Become a candidate and request votes."""
        self.state = NodeState.CANDIDATE
        self.current_term += 1
        self.voted_for = self.node_id
        self.votes_received = {self.node_id}
        self.vote_count = 1
        self.election_timer = 0
        self.election_timeout = random.randint(150, 300)
        
        # Request votes from all other nodes
        return {
            'type': 'vote_request',
            'term': self.current_term,
            'candidate_id': self.node_id,
            'last_log_index': len(self.log),
            'last_log_term': self.current_term
        }
        
    def handle_vote_request(self, msg):
        """Decide whether to grant a vote to a candidate."""
        if not self.alive:
            return None
            
        candidate_term = msg.get('term', 0)
        
        # If candidate's term is higher, update our term
        if candidate_term > self.current_term:
            self.current_term = candidate_term
            self.voted_for = None
            self.state = NodeState.FOLLOWER
        
        # Grant vote if we haven't voted this term
        if (candidate_term >= self.current_term and 
            (self.voted_for is None or self.voted_for == msg.get('candidate_id'))):
            self.voted_for = msg.get('candidate_id')
            self.election_timer = 0  # Reset timer because we heard from a candidate
            return {
                'type': 'vote_response',
                'term': self.current_term,
                'voter_id': self.node_id,
                'granted': True
            }
        
        return {
            'type': 'vote_response',
            'term': self.current_term,
            'voter_id': self.node_id,
            'granted': False
        }
        
    def handle_vote_response(self, msg):
        """Process a vote from another node."""
        if not self.alive or self.state != NodeState.CANDIDATE:
            return
            
        if msg.get('granted') and msg.get('term') == self.current_term:
            self.votes_received.add(msg.get('voter_id'))
            self.vote_count = len(self.votes_received)
            
        # Check if we won the election
        if self.vote_count > self.total_nodes // 2:
            self.become_leader()
            
    def become_leader(self):
        """Transition to leader state."""
        self.state = NodeState.LEADER
        self.votes_received.clear()
        
        # Initialize leader state
        for i in range(self.total_nodes):
            self.next_index[i] = len(self.log) + 1
            self.match_index[i] = 0
            
        # Send immediate heartbeat
        return {
            'type': 'append_entries',
            'term': self.current_term,
            'leader_id': self.node_id,
            'entries': [],
            'leader_commit': self.commit_index
        }
        
    def handle_append_entries(self, msg):
        """Process a heartbeat or log replication from the leader."""
        if not self.alive:
            return None
            
        leader_term = msg.get('term', 0)
        
        # If leader's term is lower, reject
        if leader_term < self.current_term:
            return {
                'type': 'append_response',
                'term': self.current_term,
                'follower_id': self.node_id,
                'success': False
            }
        
        # Valid leader — update our state
        self.current_term = leader_term
        self.state = NodeState.FOLLOWER
        self.election_timer = 0  # Reset because we heard from the leader
        
        # Append new entries to log
        entries = msg.get('entries', [])
        if entries:
            self.log.extend(entries)
        
        # Update commit index
        leader_commit = msg.get('leader_commit', -1)
        if leader_commit > self.commit_index:
            self.commit_index = min(leader_commit, len(self.log) - 1)
        
        return {
            'type': 'append_response',
            'term': self.current_term,
            'follower_id': self.node_id,
            'success': True
        }
        
    def handle_append_response(self, msg):
        """Process a response to our AppendEntries."""
        if not self.alive or self.state != NodeState.LEADER:
            return
            
        follower_id = msg.get('follower_id')
        
        if msg.get('success'):
            # Update match index and commit if we have a quorum
            if follower_id in self.match_index:
                self.match_index[follower_id] = len(self.log)
            
            # Check if we can commit
            match_counts = {}
            for idx in self.match_index.values():
                match_counts[idx] = match_counts.get(idx, 0) + 1
            
            for idx, count in sorted(match_counts.items(), reverse=True):
                if count > self.total_nodes // 2 and idx > self.commit_index:
                    self.commit_index = idx
                    break
        
    def update(self, dt):
        """Update node state for one frame."""
        super().update(dt)
        
        if not self.alive:
            return []
            
        actions = []
        
        # Update election timer
        if self.state != NodeState.LEADER:
            self.election_timer += 1
            if self.election_timer >= self.election_timeout:
                action = self.start_election()
                actions.append(('broadcast', action))
        
        # Leader sends heartbeats
        if self.state == NodeState.LEADER:
            self.heartbeat_timer += 1
            if self.heartbeat_timer >= self.heartbeat_interval:
                self.heartbeat_timer = 0
                actions.append(('broadcast', {
                    'type': 'append_entries',
                    'term': self.current_term,
                    'leader_id': self.node_id,
                    'entries': [],
                    'leader_commit': self.commit_index
                }))
        
        return actions


class RaftSimulation:
    """Manages the Raft consensus simulation."""
    
    def __init__(self):
        self.network = Network()
        self.nodes = []
        self.vis = Visualizer(title="Concordia — Raft")
        self.frame_count = 0
        self.client_request_timer = 0
        
        # Create nodes in a circle
        total = 5
        cx, cy = 340, 280
        radius = 180
        
        for i in range(total):
            angle = (2 * math.pi * i / total) - math.pi / 2
            x = int(cx + radius * math.cos(angle))
            y = int(cy + radius * math.sin(angle))
            node = RaftNode(i, x, y, total)
            self.nodes.append(node)
            self.network.add_node(node)
            
    def run(self):
        """Main simulation loop."""
        clock = self.vis.clock
        
        while self.vis.running:
            dt = clock.tick(60) / 1000.0 * self.vis.speed
            
            if not self.vis.paused:
                # Handle events
                if not self.vis.handle_events(self.nodes, self.network):
                    break
                
                self.frame_count += 1
                
                # Update all nodes
                for node in self.nodes:
                    node.update(dt * 60)
                    
                    # Process election and heartbeat actions
                    actions = node.update(dt * 60)
                    for action_type, action_data in actions:
                        if action_type == 'broadcast':
                            self.network.broadcast(
                                node.node_id,
                                action_data['type'],
                                action_data
                            )
                
                # Process messages
                delivered = self.network.update()
                for msg in delivered:
                    if not msg.arrived:
                        continue
                    
                    to_node = self.nodes[msg.to_id]
                    data = msg.data
                    msg_type = data.get('type', '')
                    
                    if msg_type == 'vote_request':
                        response = to_node.handle_vote_request(data)
                        if response:
                            self.network.send(to_node.node_id, msg.from_id, 
                                             'vote_response', response)
                    
                    elif msg_type == 'vote_response':
                        from_node = self.nodes[msg.from_id]
                        from_node.handle_vote_response(data)
                    
                    elif msg_type == 'append_entries':
                        response = to_node.handle_append_entries(data)
                        if response:
                            self.network.send(to_node.node_id, msg.from_id,
                                             'append_response', response)
                    
                    elif msg_type == 'append_response':
                        from_node = self.nodes[msg.from_id]
                        from_node.handle_append_response(data)
                
                # Simulate client requests to the leader
                self.client_request_timer += 1
                if self.client_request_timer >= 80:
                    self.client_request_timer = 0
                    leader = self._get_leader()
                    if leader:
                        entry = f"val_{self.frame_count}"
                        leader.log.append(entry)
                        # Leader replicates to followers
                        for node in self.nodes:
                            if node.node_id != leader.node_id:
                                self.network.send(
                                    leader.node_id, node.node_id,
                                    'append_entries', {
                                        'type': 'append_entries',
                                        'term': leader.current_term,
                                        'leader_id': leader.node_id,
                                        'entries': [entry],
                                        'leader_commit': leader.commit_index
                                    })
            
            # Render
            self.vis.draw(self.nodes, self.network, "Raft")
            
    def _get_leader(self):
        """Find the current leader, if any."""
        for node in self.nodes:
            if node.alive and node.state == NodeState.LEADER:
                return node
        return None


if __name__ == '__main__':
    sim = RaftSimulation()
    sim.run()
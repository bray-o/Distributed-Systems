"""
Concordia — Paxos Consensus Simulation

Paxos is the original distributed consensus algorithm, designed by
Leslie Lamport. It's notoriously difficult to understand — Lamport
himself described it using a fictional parliament on a Greek island.

This simulation shows the core Paxos protocol:
- Proposers propose values
- Acceptors accept or reject proposals
- A value is chosen when a majority of acceptors agree

Unlike Raft, Paxos has no permanent leader. Any node can propose.
This makes it more flexible but harder to reason about.

How to interact:
- Click a node to crash or recover it
- Press P to toggle network partition
- Press D/F to increase/decrease message drop rate
- Press K/L to decrease/increase network latency
- Press UP/DOWN to change simulation speed
- Press SPACE to pause
- Press R to reset
- Press N to start a new proposal from a random alive node
"""

import sys
import os
import random
import math

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from shared.node import Node, NodeState
from shared.network import Network
from shared.visualizer import Visualizer


class PaxosNode(Node):
    """A node running the Paxos consensus algorithm."""
    
    def __init__(self, node_id, x, y, total_nodes):
        super().__init__(node_id, x, y)
        self.total_nodes = total_nodes
        
        # Paxos-specific state
        self.proposal_number = 0
        self.promised_number = -1
        self.accepted_number = -1
        self.accepted_value = None
        
        # Multi-Paxos log
        self.log = []
        self.committed = []
        
        # Role
        self.is_proposer = False
        self.prepare_responses = {}
        self.accept_responses = {}
        self.proposed_value = None
        self.proposal_active = False
        
        # Timer for retrying proposals
        self.retry_timer = 0
        self.retry_timeout = random.randint(200, 400)
        
    def crash(self):
        super().crash()
        self.is_proposer = False
        self.proposal_active = False
        self.prepare_responses.clear()
        self.accept_responses.clear()
        
    def recover(self):
        super().recover()
        self.is_proposer = False
        self.proposal_active = False
        
    def start_proposal(self, value):
        """Begin a new Paxos proposal."""
        if not self.alive:
            return None
            
        self.is_proposer = True
        self.proposal_active = True
        self.proposal_number += self.total_nodes  # Ensure unique proposal numbers
        self.proposed_value = value
        self.prepare_responses.clear()
        self.accept_responses.clear()
        self.prepare_responses[self.node_id] = True
        self.retry_timer = 0
        
        # Phase 1: Prepare
        return {
            'type': 'prepare',
            'proposal_number': self.proposal_number,
            'proposer_id': self.node_id
        }
        
    def handle_prepare(self, msg):
        """Phase 1: Respond to a prepare request."""
        if not self.alive:
            return None
            
        proposal_number = msg.get('proposal_number', 0)
        
        # Only promise if the proposal number is higher than what we've seen
        if proposal_number > self.promised_number:
            self.promised_number = proposal_number
            
            response = {
                'type': 'promise',
                'proposal_number': proposal_number,
                'proposer_id': msg.get('proposer_id'),
                'acceptor_id': self.node_id,
                'accepted_number': self.accepted_number,
                'accepted_value': self.accepted_value
            }
            return response
        
        return {
            'type': 'reject',
            'proposal_number': proposal_number,
            'acceptor_id': self.node_id,
            'reason': 'already promised higher'
        }
        
    def handle_promise(self, msg):
        """Phase 1 result: Collect promises from acceptors."""
        if not self.alive or not self.is_proposer:
            return None
            
        if msg.get('proposal_number') == self.proposal_number:
            acceptor_id = msg.get('acceptor_id')
            self.prepare_responses[acceptor_id] = True
            
            # Track the highest accepted value from any acceptor
            if msg.get('accepted_value') is not None:
                acc_num = msg.get('accepted_number', -1)
                if acc_num > self.accepted_number:
                    self.accepted_number = acc_num
                    self.proposed_value = msg.get('accepted_value')
            
            # Phase 2: If we have majority promises, send accept
            if len(self.prepare_responses) > self.total_nodes // 2:
                return {
                    'type': 'accept',
                    'proposal_number': self.proposal_number,
                    'proposer_id': self.node_id,
                    'value': self.proposed_value
                }
        
        return None
        
    def handle_accept(self, msg):
        """Phase 2: Decide whether to accept a proposed value."""
        if not self.alive:
            return None
            
        proposal_number = msg.get('proposal_number', 0)
        
        # Accept if the proposal number matches our promise
        if proposal_number >= self.promised_number:
            self.promised_number = proposal_number
            self.accepted_number = proposal_number
            self.accepted_value = msg.get('value')
            
            return {
                'type': 'accepted',
                'proposal_number': proposal_number,
                'proposer_id': msg.get('proposer_id'),
                'acceptor_id': self.node_id,
                'value': self.accepted_value
            }
        
        return None
        
    def handle_accepted(self, msg):
        """Phase 2 result: Check if the value is chosen."""
        if not self.alive or not self.is_proposer:
            return None
            
        if msg.get('proposal_number') == self.proposal_number:
            acceptor_id = msg.get('acceptor_id')
            self.accept_responses[acceptor_id] = True
            
            # Value is chosen when majority accepts
            if len(self.accept_responses) > self.total_nodes // 2:
                value = msg.get('value')
                self.log.append(value)
                self.committed.append(value)
                self.proposal_active = False
                self.is_proposer = False
                self.prepare_responses.clear()
                self.accept_responses.clear()
                return {
                    'type': 'chosen',
                    'value': value,
                    'proposer_id': self.node_id
                }
        
        return None
        
    def handle_chosen(self, msg):
        """A value has been chosen by consensus."""
        if not self.alive:
            return
            
        value = msg.get('value')
        if value not in self.log:
            self.log.append(value)
            self.committed.append(value)
        
    def update(self, dt):
        """Update node state for one frame."""
        super().update(dt)
        
        if not self.alive:
            return []
            
        actions = []
        
        # Retry proposals that timed out
        if self.proposal_active:
            self.retry_timer += 1
            if self.retry_timer >= self.retry_timeout:
                self.retry_timer = 0
                self.retry_timeout = random.randint(200, 400)
                # Re-send prepare
                actions.append(('broadcast', {
                    'type': 'prepare',
                    'proposal_number': self.proposal_number,
                    'proposer_id': self.node_id
                }))
        
        return actions


class PaxosSimulation:
    """Manages the Paxos consensus simulation."""
    
    def __init__(self):
        self.network = Network()
        self.nodes = []
        self.vis = Visualizer(title="Concordia — Paxos")
        self.frame_count = 0
        self.value_counter = 0
        
        # Create nodes in a circle
        total = 5
        cx, cy = 340, 280
        radius = 180
        
        for i in range(total):
            angle = (2 * math.pi * i / total) - math.pi / 2
            x = int(cx + radius * math.cos(angle))
            y = int(cy + radius * math.sin(angle))
            node = PaxosNode(i, x, y, total)
            self.nodes.append(node)
            self.network.add_node(node)
            
    def run(self):
        """Main simulation loop."""
        clock = self.vis.clock
        
        while self.vis.running:
            dt = clock.tick(60) / 1000.0 * self.vis.speed
            
            if not self.vis.paused:
                if not self.vis.handle_events(self.nodes, self.network):
                    break
                
                self.frame_count += 1
                
                # Handle N key — start new proposal
                keys = __import__('pygame').key.get_pressed()
                if keys[__import__('pygame').K_n]:
                    # Start proposal from a random alive node
                    alive_nodes = [n for n in self.nodes if n.alive and not n.proposal_active]
                    if alive_nodes:
                        proposer = random.choice(alive_nodes)
                        self.value_counter += 1
                        value = f"val_{self.value_counter}"
                        action = proposer.start_proposal(value)
                        if action:
                            self.network.broadcast(proposer.node_id, 'prepare', action)
                
                # Update all nodes
                for node in self.nodes:
                    node.update(dt * 60)
                
                # Process messages
                delivered = self.network.update()
                for msg in delivered:
                    if not msg.arrived:
                        continue
                    
                    to_node = self.nodes[msg.to_id]
                    data = msg.data
                    msg_type = data.get('type', '')
                    
                    if msg_type == 'prepare':
                        response = to_node.handle_prepare(data)
                        if response:
                            self.network.send(to_node.node_id, msg.from_id, 
                                             response['type'], response)
                    
                    elif msg_type == 'promise':
                        from_node = self.nodes[msg.from_id]
                        result = from_node.handle_promise(data)
                        if result:
                            self.network.broadcast(from_node.node_id, 'accept', result)
                    
                    elif msg_type == 'accept':
                        response = to_node.handle_accept(data)
                        if response:
                            self.network.send(to_node.node_id, msg.from_id,
                                             'accepted', response)
                    
                    elif msg_type == 'accepted':
                        from_node = self.nodes[msg.from_id]
                        result = from_node.handle_accepted(data)
                        if result:
                            self.network.broadcast(from_node.node_id, 'chosen', result)
                    
                    elif msg_type == 'chosen':
                        to_node.handle_chosen(data)
            
            self.vis.draw(self.nodes, self.network, "Paxos")
            
            # Show instructions
            import pygame
            y = self.vis.height - 60
            text = self.vis.small_font.render("Press N to start a new proposal", True, (200, 200, 200))
            self.vis.screen.blit(text, (10, y))


if __name__ == '__main__':
    sim = PaxosSimulation()
    sim.run()
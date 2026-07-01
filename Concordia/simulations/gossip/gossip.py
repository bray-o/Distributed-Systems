"""
Concordia — Gossip Protocol Simulation

Gossip protocols spread information through a distributed system
by having nodes randomly share what they know with neighbors.
There's no leader. No elections. No voting. Just nodes talking.

This simulation shows:
- Information spreading exponentially through the network
- How fast a message reaches all nodes
- Resilience to node failures (click to crash)
- Network partition behavior (press P)

How to interact:
- Click a node to crash or recover it
- Press P to toggle network partition
- Press N to inject a new message at a random node
- Press UP/DOWN to change simulation speed
- Press SPACE to pause
- Press R to reset
"""

import sys
import os
import random
import math

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from shared.node import Node, NodeState
from shared.network import Network
from shared.visualizer import Visualizer


class GossipNode(Node):
    """A node running a gossip protocol."""
    
    def __init__(self, node_id, x, y, total_nodes):
        super().__init__(node_id, x, y, color=(100, 180, 100))
        self.total_nodes = total_nodes
        
        # Gossip state
        self.known_messages = {}  # message_id -> message_data
        self.round_timer = 0
        self.round_interval = 60  # Frames between gossip rounds
        
        # Track spread for visualization
        self.just_learned = False
        self.learned_timer = 0
        
    def inject_message(self, message_id, data):
        """Inject a new message into the gossip network."""
        if message_id not in self.known_messages:
            self.known_messages[message_id] = data
            self.just_learned = True
            self.learned_timer = 15
    
    def get_gossip_targets(self, fanout=2):
        """Pick random nodes to gossip with."""
        targets = []
        available = [i for i in range(self.total_nodes) 
                    if i != self.node_id]
        if available:
            targets = random.sample(available, min(fanout, len(available)))
        return targets
    
    def create_gossip_message(self, targets):
        """Share all known messages with target nodes."""
        return {
            'type': 'gossip',
            'from_id': self.node_id,
            'messages': dict(self.known_messages)
        }
    
    def handle_gossip(self, msg):
        """Receive gossip from another node and learn new messages."""
        if not self.alive:
            return None
            
        messages = msg.get('messages', {})
        new_count = 0
        
        for msg_id, data in messages.items():
            if msg_id not in self.known_messages:
                self.known_messages[msg_id] = data
                new_count += 1
        
        if new_count > 0:
            self.just_learned = True
            self.learned_timer = 15
            
        return None  # Gossip doesn't require responses
    
    def update(self, dt):
        """Update node state for one frame."""
        super().update(dt)
        
        if not self.alive:
            return []
        
        # Animation
        if self.learned_timer > 0:
            self.learned_timer -= 1
            if self.learned_timer == 0:
                self.just_learned = False
        
        actions = []
        
        # Gossip round
        if self.known_messages:
            self.round_timer += 1
            if self.round_timer >= self.round_interval:
                self.round_timer = 0
                targets = self.get_gossip_targets(fanout=2)
                for target in targets:
                    actions.append(('send', target, self.create_gossip_message(targets)))
        
        return actions
    
    def get_display_color(self):
        """Override to show when a node just learned something."""
        if self.just_learned:
            return (255, 255, 100)  # Bright yellow flash
        return super().get_display_color()


class GossipSimulation:
    """Manages the gossip protocol simulation."""
    
    def __init__(self):
        self.network = Network()
        self.nodes = []
        self.vis = Visualizer(title="Concordia — Gossip")
        self.frame_count = 0
        self.message_counter = 0
        
        # Track spread metrics
        self.infection_start_frame = 0
        self.infection_active = False
        self.infection_message_id = None
        
        # Create nodes in a circle
        total = 8
        cx, cy = 340, 280
        radius = 180
        
        for i in range(total):
            angle = (2 * math.pi * i / total) - math.pi / 2
            x = int(cx + radius * math.cos(angle))
            y = int(cy + radius * math.sin(angle))
            node = GossipNode(i, x, y, total)
            self.nodes.append(node)
            self.network.add_node(node)
    
    def inject_random(self):
        """Inject a new message at a random alive node."""
        alive = [n for n in self.nodes if n.alive]
        if alive:
            node = random.choice(alive)
            self.message_counter += 1
            node.inject_message(f"msg_{self.message_counter}", {
                'content': f"Message {self.message_counter}",
                'origin': node.node_id,
                'frame': self.frame_count
            })
            
            if not self.infection_active:
                self.infection_active = True
                self.infection_start_frame = self.frame_count
                self.infection_message_id = f"msg_{self.message_counter}"
    
    def count_infected(self, message_id):
        """Count how many nodes know a specific message."""
        count = 0
        for node in self.nodes:
            if node.alive and message_id in node.known_messages:
                count += 1
        return count
    
    def run(self):
        """Main simulation loop."""
        clock = self.vis.clock
        import pygame
        
        while self.vis.running:
            dt = clock.tick(60) / 1000.0 * self.vis.speed
            
            if not self.vis.paused:
                if not self.vis.handle_events(self.nodes, self.network):
                    break
                
                self.frame_count += 1
                
                # Handle N key
                keys = pygame.key.get_pressed()
                if keys[pygame.K_n]:
                    self.inject_random()
                
                # Update nodes
                for node in self.nodes:
                    actions = node.update(dt * 60)
                    for action_type, target, data in actions:
                        if action_type == 'send':
                            self.network.send(node.node_id, target, data['type'], data)
                
                # Process messages
                delivered = self.network.update()
                for msg in delivered:
                    if not msg.arrived:
                        continue
                    
                    to_node = self.nodes[msg.to_id]
                    msg_type = msg.data.get('type', '')
                    
                    if msg_type == 'gossip':
                        to_node.handle_gossip(msg.data)
                
                # Auto-inject periodically
                if self.frame_count % 300 == 0:
                    self.inject_random()
            
            self.vis.draw(self.nodes, self.network, "Gossip")
            
            # Show spread stats
            if self.infection_active:
                infected = self.count_infected(self.infection_message_id)
                alive_count = sum(1 for n in self.nodes if n.alive)
                elapsed = self.frame_count - self.infection_start_frame
                
                stat_y = self.vis.height - 80
                stat_text = self.vis.small_font.render(
                    f"Spread: {infected}/{alive_count} nodes in {elapsed} frames",
                    True, (200, 200, 200))
                self.vis.screen.blit(stat_text, (10, stat_y))
                
                if infected >= alive_count:
                    self.infection_active = False


if __name__ == '__main__':
    sim = GossipSimulation()
    sim.run()
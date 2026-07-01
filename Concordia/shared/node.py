"""
Concordia — Base Node Class
Represents a single node in any consensus simulation.
"""

import random
import time
from enum import Enum


class NodeState(Enum):
    FOLLOWER = "follower"
    CANDIDATE = "candidate"
    LEADER = "leader"


class Node:
    """Base class for all consensus nodes."""
    
    def __init__(self, node_id, x, y, color=(100, 100, 255)):
        self.node_id = node_id
        self.x = x
        self.y = y
        self.color = color
        self.state = NodeState.FOLLOWER
        self.radius = 25
        self.alive = True
        
        # Animation
        self.pulse = 0.0
        self.flash_color = None
        self.flash_timer = 0
        
        # Log
        self.log = []
        self.commit_index = -1
        
    def crash(self):
        """Crash this node. It stops responding."""
        self.alive = False
        self.state = NodeState.FOLLOWER
        self.flash_color = (255, 50, 50)
        self.flash_timer = 10
        
    def recover(self):
        """Recover a crashed node."""
        self.alive = True
        self.flash_color = (50, 255, 50)
        self.flash_timer = 10
        
    def update(self, dt):
        """Update animation state."""
        self.pulse += dt * 2
        if self.flash_timer > 0:
            self.flash_timer -= 1
            
    def get_display_color(self):
        """Get the current display color based on state and animations."""
        if self.flash_timer > 0 and self.flash_color:
            return self.flash_color
        
        if not self.alive:
            return (80, 80, 80)
        
        if self.state == NodeState.LEADER:
            return (255, 215, 0)  # Gold
        elif self.state == NodeState.CANDIDATE:
            return (255, 165, 0)  # Orange
        else:
            return self.color  # Default follower color
        
    def get_log_summary(self):
        """Return a short summary of the node's log."""
        if not self.log:
            return "[]"
        entries = [str(e) for e in self.log[-5:]]
        prefix = "..." if len(self.log) > 5 else ""
        return f"[{prefix}{', '.join(entries)}]"
"""
Concordia — Pygame Visualizer
Renders nodes, messages, logs, and controls for any consensus simulation.
"""

import pygame

# Colors
BLACK = (15, 15, 25)
WHITE = (240, 240, 245)
GRAY = (100, 100, 120)
LIGHT_GRAY = (60, 60, 80)
GREEN = (100, 220, 100)
RED = (220, 80, 80)
YELLOW = (255, 215, 0)
BLUE = (100, 150, 255)


class Visualizer:
    """Handles all rendering for consensus simulations."""
    
    def __init__(self, width=1000, height=600, title="Concordia"):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption(title)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 20)
        self.small_font = pygame.font.Font(None, 16)
        self.running = True
        self.paused = False
        self.speed = 1.0  # Simulation speed multiplier
        
    def handle_events(self, nodes, network):
        """Process pygame events. Returns False if quitting."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return False
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_UP:
                    self.speed = min(5.0, self.speed + 0.5)
                elif event.key == pygame.K_DOWN:
                    self.speed = max(0.5, self.speed - 0.5)
                elif event.key == pygame.K_d:
                    network.set_drop_rate(min(1.0, network.drop_rate + 0.1))
                elif event.key == pygame.K_f:
                    network.set_drop_rate(max(0.0, network.drop_rate - 0.1))
                elif event.key == pygame.K_l:
                    network.set_latency(network.base_latency + 1)
                elif event.key == pygame.K_k:
                    network.set_latency(max(1, network.base_latency - 1))
                elif event.key == pygame.K_p:
                    if network.partitioned:
                        network.disable_partition()
                    else:
                        # Partition: first half of nodes in group A
                        half = len(nodes) // 2
                        network.enable_partition(list(range(half)))
                elif event.key == pygame.K_r:
                    # Reset all nodes
                    for node in nodes:
                        node.recover()
                    network.disable_partition()
                    network.set_drop_rate(0.0)
                    network.set_latency(1, 2)
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    # Check if a node was clicked
                    mx, my = pygame.mouse.get_pos()
                    for node in nodes:
                        dx = mx - node.x
                        dy = my - node.y
                        if (dx * dx + dy * dy) < (node.radius * node.radius):
                            if node.alive:
                                node.crash()
                            else:
                                node.recover()
                            break
                            
        return True
        
    def draw(self, nodes, network, simulation_name=""):
        """Render one frame."""
        self.screen.fill(BLACK)
        
        # Draw connections between nodes
        for i, n1 in enumerate(nodes):
            for n2 in nodes[i+1:]:
                if n1.alive and n2.alive:
                    color = LIGHT_GRAY
                    # Check partition
                    if network.partitioned:
                        n1_in = n1.node_id in network.partition_group
                        n2_in = n2.node_id in network.partition_group
                        if n1_in != n2_in:
                            color = (40, 40, 50)  # Dimmed for partition
                    pygame.draw.line(self.screen, color, 
                                   (n1.x, n1.y), (n2.x, n2.y), 1)
        
        # Draw in-flight messages
        for msg in network.in_flight:
            if msg.from_id in network.nodes and msg.to_id in network.nodes:
                from_node = network.nodes[msg.from_id]
                to_node = network.nodes[msg.to_id]
                if from_node.alive and to_node.alive:
                    # Interpolate position based on remaining delay
                    total = msg.delay + 1
                    progress = 1.0 - (msg.delay / total)
                    mx = from_node.x + (to_node.x - from_node.x) * progress
                    my = from_node.y + (to_node.y - from_node.y) * progress
                    
                    color = YELLOW if msg.msg_type == "vote_request" else BLUE
                    pygame.draw.circle(self.screen, color, (int(mx), int(my)), 4)
        
        # Draw nodes
        for node in nodes:
            color = node.get_display_color()
            pulse_r = node.radius + int(3 * abs(__import__('math').sin(node.pulse)))
            
            # Glow effect for leader
            if node.state.value == "leader" and node.alive:
                glow_surf = pygame.Surface((pulse_r * 2, pulse_r * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (255, 215, 0, 40), 
                                 (pulse_r, pulse_r), pulse_r)
                self.screen.blit(glow_surf, 
                               (node.x - pulse_r, node.y - pulse_r))
            
            # Main node circle
            pygame.draw.circle(self.screen, color, (node.x, node.y), node.radius)
            pygame.draw.circle(self.screen, WHITE, (node.x, node.y), node.radius, 2)
            
            # Node ID
            id_text = self.font.render(str(node.node_id), True, WHITE)
            id_rect = id_text.get_rect(center=(node.x, node.y))
            self.screen.blit(id_text, id_rect)
            
            # State label
            if node.alive:
                state_label = node.state.value[:3].upper()
                state_text = self.small_font.render(state_label, True, WHITE)
                state_rect = state_text.get_rect(center=(node.x, node.y + node.radius + 12))
                self.screen.blit(state_text, state_rect)
            else:
                dead_text = self.small_font.render("DEAD", True, RED)
                dead_rect = dead_text.get_rect(center=(node.x, node.y + node.radius + 12))
                self.screen.blit(dead_text, dead_rect)
        
        # Draw HUD
        self._draw_hud(network, simulation_name)
        
        # Draw log panel
        self._draw_logs(nodes)
        
        pygame.display.flip()
        
    def _draw_hud(self, network, simulation_name):
        """Draw the heads-up display with controls and network state."""
        y = 10
        
        # Title
        title = self.font.render(f"Concordia — {simulation_name}", True, WHITE)
        self.screen.blit(title, (10, y))
        y += 25
        
        # Controls
        controls = [
            f"Speed: {self.speed}x (↑/↓)",
            f"Latency: {network.base_latency}+{network.jitter} (K/L)",
            f"Drop: {int(network.drop_rate * 100)}% (F/D)",
            f"Partition: {'ON' if network.partitioned else 'OFF'} (P)",
            "Click node: Crash/Recover",
            "SPACE: Pause",
            "R: Reset"
        ]
        
        for ctrl in controls:
            text = self.small_font.render(ctrl, True, GRAY)
            self.screen.blit(text, (10, y))
            y += 18
            
    def _draw_logs(self, nodes):
        """Draw log panel on the right side."""
        panel_x = self.width - 320
        panel_width = 310
        
        # Panel background
        panel_rect = pygame.Rect(panel_x, 0, panel_width, self.height)
        pygame.draw.rect(self.screen, (20, 20, 35), panel_rect)
        pygame.draw.line(self.screen, LIGHT_GRAY, (panel_x, 0), (panel_x, self.height), 1)
        
        # Title
        title = self.font.render("Node Logs", True, WHITE)
        self.screen.blit(title, (panel_x + 10, 10))
        
        y = 40
        for node in nodes:
            if not node.alive:
                continue
                
            # Node header
            color = node.get_display_color()
            header = self.small_font.render(
                f"Node {node.node_id} ({node.state.value})", True, color)
            self.screen.blit(header, (panel_x + 10, y))
            y += 18
            
            # Log entries
            log_text = node.get_log_summary()
            if len(log_text) > 60:
                log_text = log_text[:57] + "..."
            log_line = self.small_font.render(log_text, True, GRAY)
            self.screen.blit(log_line, (panel_x + 20, y))
            y += 30
            
        # Footer
        y = self.height - 50
        footer = self.small_font.render("Concordia — github.com/bray-o/concordia", True, GRAY)
        self.screen.blit(footer, (panel_x + 10, y))
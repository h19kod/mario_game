import pygame
from settings import *

class Goal(pygame.sprite.Sprite):
    """Victory flag/goal that player must reach to complete the level"""
    
    def __init__(self, x, y):
        super().__init__()
        
        # Create goal image (flag pole with flag)
        self.width = GOAL_WIDTH
        self.height = GOAL_HEIGHT
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw pole
        pole_color = (139, 69, 19)  # Brown
        pygame.draw.rect(self.image, pole_color, (5, 0, 8, self.height))
        
        # Draw flag (red triangle)
        flag_color = RED
        pygame.draw.polygon(self.image, flag_color, [(13, 5), (45, 20), (13, 35)])
        
        # Draw star on flag
        star_color = YELLOW
        pygame.draw.circle(self.image, star_color, (28, 20), 5)
        
        # Draw base
        base_color = STONE_GRAY
        pygame.draw.rect(self.image, base_color, (0, self.height - 10, self.width, 10))
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # Animation properties
        self.animation_frame = 0
        self.animation_speed = 0.1
        self.waving_offset = 0
    
    def update(self):
        """Update flag animation"""
        self.animation_frame += self.animation_speed
        if self.animation_frame >= 2 * 3.14159:  # Full circle
            self.animation_frame = 0
        
        # Gentle wave effect
        self.waving_offset = int(pygame.math.Vector2(1, 0).rotate(self.animation_frame * 50).x)
    
    def draw_pulse_glow(self, surface):
        """Draw a pulsing glow effect around the goal"""
        pulse = (pygame.math.Vector2(1, 0).rotate(self.animation_frame * 100).length() + 1) / 2
        
        # Create glow surface
        glow_surface = pygame.Surface((self.width + 40, self.height + 40), pygame.SRCALPHA)
        
        # Draw multiple layers of glow
        for i in range(5, 0, -1):
            alpha = int(30 * pulse / i)
            color = (255, 215, 0, alpha)  # Gold color
            pygame.draw.ellipse(glow_surface, color, 
                              (20 - i * 5, 20 - i * 5, 
                               self.width + i * 10, self.height + i * 10))
        
        # Blit glow behind goal
        surface.blit(glow_surface, (self.rect.x - 20, self.rect.y - 20))
    
    def check_collision(self, player):
        """Check if player has reached the goal"""
        if self.rect.colliderect(player.rect):
            # Check if player is touching the goal area
            return True
        return False

import pygame
import math
from settings import *

class Coin(pygame.sprite.Sprite):
    """Animated coin that can be collected"""
    
    def __init__(self, x, y):
        super().__init__()
        
        self.size = COIN_SIZE
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Create coin sprite
        self.create_coin_sprite()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # Animation properties
        self.animation_frame = 0
        self.animation_speed = COIN_ANIMATION_SPEED
        self.rotation_angle = 0
        self.bob_offset = 0
        self.bob_speed = 0.05
        self.bob_amount = 3
        
        # Collection animation
        self.collected = False
        self.collect_animation_progress = 0
        self.collect_speed = 0.1
    
    def create_coin_sprite(self, frame=0):
        """Create coin sprite with animation frame"""
        self.image.fill((0, 0, 0, 0))  # Clear
        
        # Coin base (golden circle)
        coin_color = (255, 215, 0)  # Gold
        highlight_color = (255, 235, 100)
        shadow_color = (218, 165, 32)
        
        # Draw coin with 3D effect
        pygame.draw.circle(self.image, shadow_color, (self.size // 2, self.size // 2), self.size // 2)
        pygame.draw.circle(self.image, coin_color, (self.size // 2, self.size // 2), self.size // 2 - 2)
        pygame.draw.circle(self.image, highlight_color, (self.size // 2 - 3, self.size // 2 - 3), self.size // 4)
        
        # Draw inner circle pattern
        inner_color = (218, 165, 32)
        pygame.draw.circle(self.image, inner_color, (self.size // 2, self.size // 2), self.size // 3)
        
        # Dollar sign or star
        symbol_color = (184, 134, 11)
        center = (self.size // 2, self.size // 2)
        
        # Draw simple star
        star_points = []
        for i in range(5):
            angle = (i * 72 - 90) * 3.14159 / 180
            x = center[0] + 6 * math.cos(angle)
            y = center[1] + 6 * math.sin(angle)
            star_points.append((x, y))
        
        if len(star_points) >= 3:
            pygame.draw.polygon(self.image, symbol_color, star_points)
    
    def update(self):
        """Update coin animation"""
        if not self.collected:
            # Rotation animation
            self.animation_frame += self.animation_speed
            if self.animation_frame >= 4:  # 4 frames in rotation cycle
                self.animation_frame = 0
            
            # Create rotated sprite using simple 2D rotation formula
            angle_rad = math.radians(self.animation_frame * 90)
            scale = abs(math.cos(angle_rad)) * 0.7 + 0.3
            new_width = int(self.size * scale)
            
            if new_width > 0:
                rotated = pygame.transform.scale(self.image, (new_width, self.size))
                
                # Center the rotated image
                new_rect = rotated.get_rect(center=self.rect.center)
                self.image = rotated
                self.rect = new_rect
            
            # Bobbing animation
            self.bob_offset = math.sin(pygame.time.get_ticks() * 0.005) * self.bob_amount
        else:
            # Collection animation
            self.collect_animation_progress += self.collect_speed
            if self.collect_animation_progress >= 1:
                self.kill()
            else:
                # Shrink and move up
                scale = 1 - self.collect_animation_progress
                new_size = int(self.size * scale)
                if new_size > 0:
                    self.image = pygame.transform.scale(self.original_image, (new_size, new_size))
                    self.rect.y -= 3  # Float up
    
    def collect(self):
        """Start collection animation"""
        if not self.collected:
            self.collected = True
            self.original_image = self.image.copy()
            return True
        return False
    
    def draw_glow(self, surface):
        """Draw glow effect around coin"""
        if not self.collected:
            glow_surface = pygame.Surface((self.size + 20, self.size + 20), pygame.SRCALPHA)
            
            # Pulsing effect
            pulse = (math.sin(pygame.time.get_ticks() * 0.01) + 1) / 2
            
            # Draw glow
            for i in range(3, 0, -1):
                alpha = int(50 * pulse / i)
                pygame.draw.circle(glow_surface, (255, 215, 0, alpha), 
                                 (self.size // 2 + 10, self.size // 2 + 10), 
                                 self.size // 2 + i * 5)
            
            surface.blit(glow_surface, (self.rect.x - 10, self.rect.y - 10))

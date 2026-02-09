import pygame
import math
from settings import *

class Platform(pygame.sprite.Sprite):
    """Enhanced platform with multiple visual styles"""
    
    def __init__(self, x, y, width, height, platform_type="ground"):
        super().__init__()
        
        self.platform_type = platform_type
        self.width = width
        self.height = height
        
        # Create platform image
        self.image = pygame.Surface((self.width, self.height))
        self.create_platform_sprite()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
    
    def create_platform_sprite(self):
        """Create platform sprite based on type"""
        if self.platform_type == "ground":
            self.create_ground_platform()
        elif self.platform_type == "grass":
            self.create_grass_platform()
        elif self.platform_type == "stone":
            self.create_stone_platform()
        elif self.platform_type == "wood":
            self.create_wood_platform()
        elif self.platform_type == "lava":
            self.create_lava_platform()
        else:
            self.create_ground_platform()
    
    def create_ground_platform(self):
        """Create ground/dirt platform"""
        # Base color
        self.image.fill(DIRT_BROWN)
        
        # Top grass layer
        grass_height = 8
        pygame.draw.rect(self.image, GRASS_GREEN, (0, 0, self.width, grass_height))
        
        # Add texture
        for i in range(0, self.width, 20):
            if i % 40 == 0:
                pygame.draw.rect(self.image, (100, 50, 10), (i + 5, 15, 8, 10))
    
    def create_grass_platform(self):
        """Create floating grass platform"""
        # Base color
        self.image.fill(GRASS_GREEN)
        
        # Darker green underside
        pygame.draw.rect(self.image, (34, 100, 34), (0, 10, self.width, self.height - 10))
        
        # Grass blades on top
        for i in range(0, self.width, 12):
            blade_height = 5 + (i % 3) * 3
            pygame.draw.line(self.image, (50, 150, 50), (i, 0), (i + 3, blade_height), 2)
        
        # Add some flowers
        flower_colors = [YELLOW, WHITE, RED]
        for i in range(20, self.width - 20, 40):
            color = flower_colors[(i // 40) % len(flower_colors)]
            pygame.draw.circle(self.image, color, (i, 5), 3)
    
    def create_stone_platform(self):
        """Create stone platform"""
        # Base gray color
        self.image.fill(STONE_GRAY)
        
        # Add stone texture
        for i in range(0, self.width, 30):
            # Stone cracks/veins
            pygame.draw.line(self.image, (80, 80, 80), (i, 5), (i + 15, self.height - 5), 2)
        
        # Border effect
        pygame.draw.rect(self.image, (60, 60, 60), (0, 0, self.width, self.height), 3)
    
    def create_wood_platform(self):
        """Create wooden platform"""
        # Base brown color
        self.image.fill((160, 82, 45))
        
        # Wood grain lines
        for i in range(5, self.height, 8):
            pygame.draw.line(self.image, (139, 69, 19), (0, i), (self.width, i), 2)
        
        # Wood knots
        for i in range(30, self.width - 30, 60):
            pygame.draw.ellipse(self.image, (101, 67, 33), (i - 3, 10, 6, 6))
        
        # Border
        pygame.draw.rect(self.image, (101, 67, 33), (0, 0, self.width, self.height), 2)
    
    def create_lava_platform(self):
        """Create lava platform (dangerous)"""
        # Base red/orange
        self.image.fill((200, 50, 0))
        
        # Lava bubbles
        for i in range(10, self.width, 25):
            pygame.draw.circle(self.image, (255, 100, 0), (i, self.height // 2), 8)
        
        # Glow on top
        pygame.draw.rect(self.image, (255, 150, 0), (0, 0, self.width, 5))
        
        # Animation - pulsing effect would be added in update
        self.pulse_phase = 0
    
    def update(self):
        """Update platform (for animated types like lava)"""
        if self.platform_type == "lava":
            self.pulse_phase += 0.1
            pulse = int(math.sin(self.pulse_phase) * 30)
            
            # Redraw with pulse
            self.image.fill((200 + pulse, 50, 0))
            for i in range(10, self.width, 25):
                pygame.draw.circle(self.image, (255, 100 + pulse, 0), (i, self.height // 2), 8)
            pygame.draw.rect(self.image, (255, 150 + pulse // 2, 0), (0, 0, self.width, 5))


class MovingPlatform(Platform):
    """Platform that moves horizontally or vertically"""
    
    def __init__(self, x, y, width, height, move_range=100, move_speed=2, move_axis="horizontal", platform_type="grass"):
        super().__init__(x, y, width, height, platform_type)
        
        self.start_x = x
        self.start_y = y
        self.move_range = move_range
        self.move_speed = move_speed
        self.move_axis = move_axis
        self.direction = 1
        self.phase = 0
    
    def update(self):
        """Update moving platform position"""
        self.phase += self.move_speed * 0.05
        
        if self.move_axis == "horizontal":
            offset = math.sin(self.phase) * self.move_range
            self.rect.x = self.start_x + offset
        else:
            offset = math.sin(self.phase) * self.move_range
            self.rect.y = self.start_y + offset


class OneWayPlatform(Platform):
    """Platform that can be jumped through from below"""
    
    def __init__(self, x, y, width, height, platform_type="grass"):
        super().__init__(x, y, width, height, platform_type)
        self.platform_type = platform_type
        self.create_platform_sprite()
    
    def create_platform_sprite(self):
        """Create one-way platform (only solid from top)"""
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw thin platform
        top_height = 10
        pygame.draw.rect(self.image, GRASS_GREEN, (0, 0, self.width, top_height))
        pygame.draw.rect(self.image, (34, 100, 34), (0, top_height, self.width, self.height - top_height))
        
        # Make rest transparent
        self.rect = self.image.get_rect()
        self.rect.x = self.start_x if hasattr(self, 'start_x') else 0
        self.rect.y = self.start_y if hasattr(self, 'start_y') else 0

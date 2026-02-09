import pygame
from settings import *

class Enemy(pygame.sprite.Sprite):
    """Enhanced enemy with better AI and animations"""
    
    def __init__(self, x, y, patrol_distance=ENEMY_PATROL_DISTANCE, enemy_type="goomba"):
        super().__init__()
        
        self.enemy_type = enemy_type
        self.width = ENEMY_WIDTH
        self.height = ENEMY_HEIGHT
        
        # Set direction before creating sprite
        self.direction = 1  # 1 for right, -1 for left
        
        # Create enemy image based on type
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.create_enemy_sprite()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # AI properties
        self.velocity_x = ENEMY_SPEED if enemy_type == "goomba" else -ENEMY_SPEED
        self.start_x = x
        self.max_distance = patrol_distance
        
        # Animation properties
        self.animation_frame = 0
        self.animation_speed = 0.1
        self.direction = 1  # 1 for right, -1 for left
        
        # State
        self.is_alive = True
        self.death_timer = 0
    
    def create_enemy_sprite(self):
        """Create enemy sprite based on type"""
        if self.enemy_type == "goomba":
            # Brown mushroom-like enemy
            body_color = (139, 69, 19)
            pygame.draw.circle(self.image, body_color, (20, 15), 15)
            pygame.draw.rect(self.image, body_color, (5, 15, 30, 25))
            
            # Eyes
            eye_color = WHITE
            pygame.draw.circle(self.image, eye_color, (12, 12), 5)
            pygame.draw.circle(self.image, eye_color, (28, 12), 5)
            
            # Pupils
            pupil_color = BLACK
            pygame.draw.circle(self.image, pupil_color, (12 + self.direction * 2, 12), 2)
            pygame.draw.circle(self.image, pupil_color, (28 + self.direction * 2, 12), 2)
            
            # Feet
            foot_color = BLACK
            pygame.draw.rect(self.image, foot_color, (5, 35, 12, 5))
            pygame.draw.rect(self.image, foot_color, (23, 35, 12, 5))
        
        elif self.enemy_type == "slime":
            # Green slime
            body_color = (50, 205, 50)
            pygame.draw.ellipse(self.image, body_color, (5, 10, 30, 25))
            
            # Eyes
            eye_color = WHITE
            pygame.draw.circle(self.image, eye_color, (15, 15), 5)
            pygame.draw.circle(self.image, eye_color, (25, 15), 5)
            
            # Pupils
            pupil_color = BLACK
            pygame.draw.circle(self.image, pupil_color, (15, 15), 2)
            pygame.draw.circle(self.image, pupil_color, (25, 15), 2)
        
        else:
            # Default blue enemy
            self.image.fill(BLUE)
            
            # Eyes
            eye_color = WHITE
            pygame.draw.circle(self.image, eye_color, (12, 15), 6)
            pygame.draw.circle(self.image, eye_color, (28, 15), 6)
            
            # Angry eyebrows
            brow_color = BLACK
            pygame.draw.line(self.image, brow_color, (8, 8), (16, 12), 3)
            pygame.draw.line(self.image, brow_color, (32, 8), (24, 12), 3)
    
    def update(self):
        """Update enemy position and animation"""
        if self.is_alive:
            self.move()
            self.animate()
        else:
            self.handle_death()
    
    def move(self):
        """Move enemy and patrol"""
        self.rect.x += self.velocity_x
        
        # Check patrol bounds
        if abs(self.rect.x - self.start_x) > self.max_distance:
            self.velocity_x *= -1
            self.direction *= -1
            # Flip sprite
            self.image = pygame.transform.flip(self.image, True, False)
    
    def animate(self):
        """Animate enemy"""
        self.animation_frame += self.animation_speed
        if self.animation_frame >= 2:
            self.animation_frame = 0
    
    def handle_death(self):
        """Handle enemy death animation"""
        current_time = pygame.time.get_ticks()
        if current_time - self.death_timer > 500:  # Remove after 500ms
            self.kill()
    
    def check_collision(self, player):
        """Check collision with player"""
        if not self.is_alive:
            return None
        
        if self.rect.colliderect(player.rect):
            # Check if player jumped on top
            if (player.velocity_y > 0 and 
                player.rect.bottom < self.rect.centery + 10 and
                player.rect.bottom > self.rect.top):
                
                self.die()
                return "kill"
            else:
                return "die"
        return None
    
    def die(self):
        """Kill the enemy"""
        self.is_alive = False
        self.death_timer = pygame.time.get_ticks()
        
        # Flatten enemy
        self.image = pygame.transform.scale(self.image, (self.width, self.height // 2))
        self.rect.y += self.height // 2
    
    def set_patrol_bounds(self, min_x, max_x):
        """Set patrol bounds based on platform"""
        self.start_x = min_x
        self.max_distance = max_x - min_x

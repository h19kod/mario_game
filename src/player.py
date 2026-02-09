import pygame
from settings import *

class Player(pygame.sprite.Sprite):
    """Enhanced player with health, animations, and invincibility"""
    
    def __init__(self, x, y):
        super().__init__()
        
        # Create player image
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw player body
        body_color = (30, 144, 255)  # Blue shirt
        pygame.draw.rect(self.image, body_color, (5, 15, 30, 35))
        
        # Draw head
        head_color = (255, 200, 150)  # Skin tone
        pygame.draw.circle(self.image, head_color, (20, 10), 12)
        
        # Draw eyes
        eye_color = BLACK
        pygame.draw.circle(self.image, eye_color, (16, 8), 2)
        pygame.draw.circle(self.image, eye_color, (24, 8), 2)
        
        # Draw legs
        leg_color = (0, 0, 139)  # Dark blue pants
        pygame.draw.rect(self.image, leg_color, (8, 50, 10, 10))
        pygame.draw.rect(self.image, leg_color, (22, 50, 10, 10))
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # Physics
        self.velocity_x = 0
        self.velocity_y = 0
        self.on_ground = False
        self.speed = PLAYER_SPEED
        
        # Health system
        self.health = MAX_HEALTH
        self.max_health = MAX_HEALTH
        self.invincible = False
        self.invincible_timer = 0
        self.invincible_duration = INVINCIBILITY_DURATION
        
        # Animation properties
        self.facing_right = True
        self.animation_state = ANIMATION_IDLE
        self.animation_frame = 0
        self.animation_speed = 0.15
        
        # Movement state
        self.is_moving = False
        self.is_jumping = False
        
        # Sound placeholder
        self.sound_manager = None
    
    def update(self):
        """Update player state and physics"""
        self.handle_input()
        self.apply_gravity()
        self.move()
        self.check_bounds()
        self.update_invincibility()
        self.animate()
    
    def handle_input(self):
        """Handle keyboard input"""
        keys = pygame.key.get_pressed()
        
        # Horizontal movement
        self.velocity_x = 0
        self.is_moving = False
        
        if keys[pygame.K_LEFT]:
            self.velocity_x = -self.speed
            self.facing_right = False
            self.is_moving = True
        if keys[pygame.K_RIGHT]:
            self.velocity_x = self.speed
            self.facing_right = True
            self.is_moving = True
        
        # Jump
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            if self.on_ground:
                self.jump()
    
    def jump(self):
        """Make player jump"""
        self.velocity_y = JUMP_POWER
        self.on_ground = False
        self.is_jumping = True
    
    def apply_gravity(self):
        """Apply gravity to player"""
        self.velocity_y += GRAVITY
        if self.velocity_y > 15:  # Terminal velocity
            self.velocity_y = 15
    
    def move(self):
        """Update player position"""
        # Move horizontally
        self.rect.x += self.velocity_x
        
        # Move vertically
        self.rect.y += self.velocity_y
    
    def check_bounds(self):
        """Keep player within screen bounds"""
        # Left boundary
        if self.rect.left < 0:
            self.rect.left = 0
        
        # Right boundary
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        
        # Bottom boundary (fall off screen = death)
        if self.rect.top > SCREEN_HEIGHT:
            self.health = 0
    
    def update_invincibility(self):
        """Update invincibility timer"""
        if self.invincible:
            current_time = pygame.time.get_ticks()
            if current_time - self.invincible_timer > self.invincible_duration:
                self.invincible = False
    
    def animate(self):
        """Animate player sprite based on state"""
        self.animation_frame += self.animation_speed
        
        # Determine animation state
        if not self.on_ground:
            if self.velocity_y < 0:
                self.animation_state = ANIMATION_JUMP
            else:
                self.animation_state = ANIMATION_FALL
        elif self.is_moving:
            self.animation_state = ANIMATION_RUN
        else:
            self.animation_state = ANIMATION_IDLE
        
        # Reset frame for different states
        if self.animation_state == ANIMATION_IDLE:
            if self.animation_frame > 4:
                self.animation_frame = 0
        elif self.animation_state == ANIMATION_RUN:
            if self.animation_frame > 7:
                self.animation_frame = 0
        elif self.animation_state in [ANIMATION_JUMP, ANIMATION_FALL]:
            if self.animation_frame > 1:
                self.animation_frame = 0
    
    def take_damage(self):
        """Take damage if not invincible"""
        if not self.invincible:
            self.health -= 1
            self.invincible = True
            self.invincible_timer = pygame.time.get_ticks()
            
            # Bounce back
            self.velocity_y = -8
            
            return True
        return False
    
    def heal(self, amount=1):
        """Heal the player"""
        self.health = min(self.health + amount, self.max_health)
    
    def set_sound_manager(self, sound_manager):
        """Set sound manager for playing sounds"""
        self.sound_manager = sound_manager
    
    def draw_health_bar(self, surface, x, y):
        """Draw health bar for player"""
        bar_width = UI_BAR_WIDTH
        bar_height = UI_BAR_HEIGHT
        
        # Background bar
        bg_rect = pygame.Rect(x, y, bar_width, bar_height)
        pygame.draw.rect(surface, RED, bg_rect)
        
        # Health bar
        health_ratio = self.health / self.max_health
        health_width = int(bar_width * health_ratio)
        health_rect = pygame.Rect(x, y, health_width, bar_height)
        pygame.draw.rect(surface, GREEN, health_rect)
        
        # Border
        pygame.draw.rect(surface, WHITE, bg_rect, 2)
        
        # Health text
        font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_SMALL)
        text = font.render(f"{self.health}/{self.max_health}", True, WHITE)
        text_rect = text.get_rect(center=(x + bar_width // 2, y + bar_height // 2))
        surface.blit(text, text_rect)
    
    def draw_invincibility_effect(self, surface):
        """Draw invincibility flickering effect"""
        if self.invincible:
            # Flicker effect
            if (pygame.time.get_ticks() // 100) % 2 == 0:
                # Create a semi-transparent overlay
                overlay = self.image.copy()
                overlay.fill((255, 255, 255, 128), special_flags=pygame.BLEND_ADD)
                surface.blit(overlay, self.rect)

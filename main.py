import pygame
import sys
import numpy as np
import random
from settings import *

class SoundManager:
    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        self.sounds = {}
        self.generate_sounds()

    def generate_sounds(self):
        # Generate simple square waves
        self.sounds['jump'] = self.make_sound(440, 0.1)
        self.sounds['coin'] = self.make_sound(880, 0.1)
        self.sounds['stomp'] = self.make_sound(220, 0.1)
        self.sounds['bump'] = self.make_sound(110, 0.05)
        self.sounds['powerup'] = self.make_sound(660, 0.3)
        self.sounds['fireball'] = self.make_sound(1200, 0.05)
        self.sounds['die'] = self.make_sound(150, 0.5)
        self.sounds['win'] = self.make_sound(550, 1.0)

    def make_sound(self, frequency, duration):
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        t = np.linspace(0, duration, n_samples, False)
        
        # Square wave
        wave = 32767 * np.sign(np.sin(2 * np.pi * frequency * t))
        wave = wave.astype(np.int16)
        
        # Stereo
        stereo = np.column_stack((wave, wave))
        return pygame.sndarray.make_sound(stereo)

    def play(self, name):
        if name in self.sounds:
            self.sounds[name].play()

    def play_music(self):
        # Simple arpeggio loop
        try:
            pygame.mixer.music.load(self.make_music())
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)
        except:
            pass

    def make_music(self):
        # Generate a WAV file in memory for music
        sample_rate = 44100
        duration = 0.2
        freq = [261, 329, 392, 523] # C major arpeggio
        buffer = np.zeros((int(sample_rate * duration * len(freq)), 2), dtype=np.int16)
        max_sample = 2**(16 - 1) - 1
        
        for i, f in enumerate(freq):
            n_samples = int(sample_rate * duration)
            t = np.linspace(0, duration, n_samples, False)
            wave = max_sample * np.sign(np.sin(2 * np.pi * f * t))
            wave = wave.astype(np.int16)
            start = i * n_samples
            buffer[start:start+n_samples, 0] = wave
            buffer[start:start+n_samples, 1] = wave
            
        return pygame.sndarray.make_sound(buffer)

class SpriteSheet:
    # Placeholder for sprite sheet handling if we had images
    pass

class Player(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((20, 30))
        self.image.fill(MARIO_RED)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, 0)
        self.acc = pygame.math.Vector2(0, 0)
        self.jumping = False
        self.air_timer = 0
        self.facing_right = True
        self.state = "small" # small, big, fire
        self.invincible = False
        self.invincible_timer = 0
        self.current_frame = 0
        self.last_update = 0
        self.cutscene_state = None # sliding, walking_castle, hidden

    def handle_cutscene(self):
        if self.cutscene_state == "sliding":
            self.rect.y += 4 # Faster slide
            # Check if hit ground (not flag)
            hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
            for hit in hits:
                if isinstance(hit, Block) and hit.type != "flag":
                    self.rect.bottom = hit.rect.top
                    self.cutscene_state = "walking_castle"
                    self.facing_right = True
                    self.vel.x = 4 # Faster walk
                    break
                
        elif self.cutscene_state == "walking_castle":
            self.rect.x += 4 # Faster walk
            self.animate()
            # Check if reached castle door (approx 200 pixels right of flag)
            # Or check collision with castle object if I add one
            # For now, just walk off screen or check x
            if self.rect.x > self.game.level_width - 500: # Assuming castle is near end
                self.cutscene_state = "hidden"
                # Trigger castle flag
                if hasattr(self.game, 'castle_flag'):
                    self.game.castle_flag.rising = True
                self.game.cutscene_timer = 120 # 2 seconds
                
        elif self.cutscene_state == "hidden":
            pass # Wait for timer in Game.update

    def update(self):
        if self.cutscene_state:
            self.handle_cutscene()
            self.animate()
            return

        self.acc = pygame.math.Vector2(0, PLAYER_GRAV)
        keys = pygame.key.get_pressed()
        
        speed_mult = 1.5 if keys[pygame.K_x] else 1.0
        
        if keys[pygame.K_LEFT]:
            self.acc.x = -PLAYER_ACC * speed_mult
            self.facing_right = False
        if keys[pygame.K_RIGHT]:
            self.acc.x = PLAYER_ACC * speed_mult
            self.facing_right = True
            
        # Auto-Jump (Bunny Hop)
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            self.jump()
            
        # Friction
        self.acc.x += self.vel.x * PLAYER_FRICTION
        self.vel += self.acc
        
        # Max speed check
        max_speed = PLAYER_SPEED_MAX * speed_mult
        if abs(self.vel.x) > max_speed:
            self.vel.x = max_speed * (1 if self.vel.x > 0 else -1)
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
            
        self.pos.x += self.vel.x
        self.rect.x = self.pos.x
        self.check_collision_x()
        
        self.pos.y += self.vel.y
        self.rect.y = self.pos.y
        self.check_collision_y()
        
        if self.vel.y != 0:
            self.air_timer += 1
        else:
            self.air_timer = 0
        
        # Check for death
        if self.rect.top > HEIGHT:
            self.game.lives -= 1
            self.game.sound_manager.play('die')
            if self.game.lives > 0:
                self.game.new()
            else:
                self.game.state = "gameover"
            
        # Invincibility
        if self.invincible:
            if pygame.time.get_ticks() - self.invincible_timer > 2000:
                self.invincible = False
                
        self.animate()

    def shoot(self):
        if self.state == "fire":
            direction = 1 if self.facing_right else -1
            Fireball(self.game, self.rect.centerx, self.rect.centery, direction)
            self.game.sound_manager.play('fireball')

    def animate(self):
        # Simple color change for animation/state
        if self.invincible and (pygame.time.get_ticks() // 100) % 2 == 0:
            self.image.set_alpha(128)
        else:
            self.image.set_alpha(255)
            
        # Update frame
        if abs(self.vel.x) > 0.5:
            self.walk_frame = (self.walk_frame + 0.2) % 2
        else:
            self.walk_frame = 0
            
        # Squash and Stretch
        width, height = 20, 30
        if self.state == "big" or self.state == "fire":
            height = 60
            
        if self.vel.y < 0: # Jumping
            width -= 2
            height += 4
        elif self.vel.y > 0: # Falling
            width += 2
            height -= 2
            
        if self.state == "small":
            self.image = pygame.Surface((width, height))
            self.image.fill(MARIO_RED)
            self.rect.size = (width, height) # Update rect size
            # Legs
            if int(self.walk_frame) == 0:
                pygame.draw.rect(self.image, BLACK, (3, height-5, 4, 5))
                pygame.draw.rect(self.image, BLACK, (width-7, height-5, 4, 5))
            else:
                pygame.draw.rect(self.image, BLACK, (0, height-5, 4, 5))
                pygame.draw.rect(self.image, BLACK, (width-4, height-5, 4, 5))
                
        elif self.state == "big":
            self.image = pygame.Surface((width, height))
            self.image.fill(MARIO_RED)
            self.rect.size = (width, height)
            # Add overalls
            pygame.draw.rect(self.image, MARIO_OVERALLS, (0, height-20, width, 20))
            # Legs
            if int(self.walk_frame) == 0:
                pygame.draw.rect(self.image, BLACK, (3, height-5, 4, 5))
                pygame.draw.rect(self.image, BLACK, (width-7, height-5, 4, 5))
            else:
                pygame.draw.rect(self.image, BLACK, (0, height-5, 4, 5))
                pygame.draw.rect(self.image, BLACK, (width-4, height-5, 4, 5))
                
        elif self.state == "fire":
            self.image = pygame.Surface((width, height))
            self.image.fill(WHITE)
            self.rect.size = (width, height)
            # Add overalls
            pygame.draw.rect(self.image, MARIO_RED, (0, height-20, width, 20))
            # Legs
            if int(self.walk_frame) == 0:
                pygame.draw.rect(self.image, BLACK, (3, height-5, 4, 5))
                pygame.draw.rect(self.image, BLACK, (width-7, height-5, 4, 5))
            else:
                pygame.draw.rect(self.image, BLACK, (0, height-5, 4, 5))
                pygame.draw.rect(self.image, BLACK, (width-4, height-5, 4, 5))
            
        # Draw direction
        eye_x = width-7 if self.facing_right else 3
        pygame.draw.rect(self.image, BLACK, (eye_x, 5, 4, 5))

    def jump(self):
        if self.air_timer < 6:
            self.vel.y = -PLAYER_JUMP
            self.jumping = True
            self.air_timer = 100 # Prevent double jump

    def cut_jump(self):
        if self.jumping:
            if self.vel.y < -3:
                self.vel.y = -3


    def check_collision_x(self):
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        for hit in hits:
            if self.vel.x > 0: # Moving right
                self.rect.right = hit.rect.left
                self.pos.x = self.rect.x
                self.vel.x = 0
            elif self.vel.x < 0: # Moving left
                self.rect.left = hit.rect.right
                self.pos.x = self.rect.x
                self.vel.x = 0

    def check_collision_y(self):
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        for hit in hits:
            if self.vel.y > 0: # Falling
                self.rect.bottom = hit.rect.top
                self.pos.y = self.rect.y
                self.vel.y = 0
                self.jumping = False
            elif self.vel.y < 0: # Jumping up
                self.rect.top = hit.rect.bottom
                self.pos.y = self.rect.y
                self.vel.y = 0
                # Bump block
                if isinstance(hit, Brick) or isinstance(hit, QuestionBlock):
                    hit.bump(self.state)

    def get_hit(self):
        if not self.invincible:
            if self.state == "big" or self.state == "fire":
                self.state = "small"
                self.invincible = True
                self.invincible_timer = pygame.time.get_ticks()
                self.rect.y += 30 # Adjust position to avoid getting stuck
                self.game.sound_manager.play('bump')
            else:
                self.game.lives -= 1
                self.game.sound_manager.play('die')
                if self.game.lives > 0:
                    self.game.new()
                else:
                    self.game.state = "gameover"

class Block(pygame.sprite.Sprite):
    def __init__(self, game, x, y, color, type):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.type = type
        
        # Border
        if self.type != "flag":
            pygame.draw.rect(self.image, BLACK, (0, 0, TILE_SIZE, TILE_SIZE), 1)
        
        if self.type == "flag":
            self.image.fill(SKY_BLUE) # Transparent-ish
            pygame.draw.rect(self.image, WHITE, (18, 0, 4, TILE_SIZE))
            # Add a ball on top if it's the top block?
            # For now just the pole


class Brick(Block):
    def __init__(self, game, x, y):
        super().__init__(game, x, y, BRICK_COLOR, "brick")
        # Brick texture
        pygame.draw.line(self.image, BLACK, (0, 10), (40, 10), 2)
        pygame.draw.line(self.image, BLACK, (0, 20), (40, 20), 2)
        pygame.draw.line(self.image, BLACK, (0, 30), (40, 30), 2)
        pygame.draw.line(self.image, BLACK, (20, 0), (20, 10), 2)
        pygame.draw.line(self.image, BLACK, (10, 10), (10, 20), 2)
        pygame.draw.line(self.image, BLACK, (30, 10), (30, 20), 2)
        pygame.draw.line(self.image, BLACK, (20, 20), (20, 30), 2)

    def bump(self, player_state):
        if player_state == "big" or player_state == "fire":
            self.kill()
            self.game.sound_manager.play('bump') # Break sound?
            self.game.shake_timer = 10
            for i in range(4):
                Particle(self.game, self.rect.centerx, self.rect.centery, BRICK_COLOR)
        else:
            # Bump animation (move up and down)
            pass

class QuestionBlock(Block):
    def __init__(self, game, x, y, content="coin"):
        super().__init__(game, x, y, QUESTION_BLOCK_COLOR, "question")
        self.content = content
        self.active = True
        # Question mark
        font = pygame.font.SysFont("Arial", 30, bold=True)
        text = font.render("?", True, BROWN)
        self.image.blit(text, (10, 5))

    def bump(self, player_state):
        if self.active:
            self.active = False
            self.image.fill(BROWN) # Empty block color
            pygame.draw.rect(self.image, BLACK, (0, 0, TILE_SIZE, TILE_SIZE), 1)
            
            if self.content == "coin":
                self.game.score += 200
                self.game.coins += 1
                # Spawn floating coin
                Coin(self.game, self.rect.centerx, self.rect.top)
            elif self.content == "mushroom":
                Mushroom(self.game, self.rect.centerx, self.rect.top)

class Pipe(Block):
    def __init__(self, game, x, y, part):
        super().__init__(game, x, y, PIPE_GREEN, "pipe")
        if part == "top":
            pygame.draw.rect(self.image, PIPE_DARK_GREEN, (0, 0, 40, 10))
        else:
            pygame.draw.rect(self.image, PIPE_DARK_GREEN, (5, 0, 30, 40))

class Enemy(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((30, 30))
        self.image.fill(GOOMBA_BROWN)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y + 10 # Adjust for size difference
        self.vel_x = -2
        self.vel_y = 0
        
        # Eyes
        pygame.draw.rect(self.image, WHITE, (5, 5, 8, 8))
        pygame.draw.rect(self.image, WHITE, (17, 5, 8, 8))
        pygame.draw.rect(self.image, BLACK, (7, 7, 4, 4))
        pygame.draw.rect(self.image, BLACK, (19, 7, 4, 4))

    def update(self):
        self.vel_y += PLAYER_GRAV
        self.rect.y += self.vel_y
        
        # Vertical collision
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        for hit in hits:
            if self.vel_y > 0:
                self.rect.bottom = hit.rect.top
                self.vel_y = 0
                
        self.rect.x += self.vel_x
        
        # Horizontal collision (turn around)
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        if hits:
            self.vel_x *= -1
            self.rect.x += self.vel_x # Move back
            
        # Fall off map
        if self.rect.top > HEIGHT:
            self.kill()

    def stomp(self):
        self.kill()
        self.game.score += 100
        self.game.sound_manager.play('stomp')

class Particle(pygame.sprite.Sprite):
    def __init__(self, game, x, y, color):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((5, 5))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.vel_x = random.uniform(-5, 5)
        self.vel_y = random.uniform(-5, 5)
        self.timer = 0
        self.game.all_sprites.add(self)
        
    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.vel_y += 0.5 # Gravity
        self.timer += 1
        if self.timer > 60:
            self.kill()

class Cloud(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((100, 40), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, WHITE, (0, 0, 100, 40))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = random.uniform(0.1, 0.5)
        # Don't add to all_sprites, handled manually
        
    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.rect.left = self.game.level_width

class Bush(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((80, 40), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, LEAF_GREEN, (0, 0, 80, 40))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.bottom = y
        self.game.all_sprites.add(self)

class Flag(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        # Draw flag (triangle)
        pygame.draw.polygon(self.image, RED, [(22, 0), (40, 10), (22, 20)])
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.start_y = y
        self.end_y = y + 10 * TILE_SIZE # Slide down 10 blocks
        self.sliding = False
        self.game.all_sprites.add(self)
        self.game.items.add(self) # Add to items for drawing order? No, items are drawn.
        
    def update(self):
        if self.sliding:
            if self.rect.y < self.end_y:
                self.rect.y += 2
            else:
                self.sliding = False

class CastleFlag(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        # Draw flag (triangle)
        pygame.draw.polygon(self.image, RED, [(22, 0), (40, 10), (22, 20)])
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.start_y = y
        self.end_y = y - 40 # Rise up 1 block
        self.rising = False
        self.game.all_sprites.add(self)
        
    def update(self):
        if self.rising:
            if self.rect.y > self.end_y:
                self.rect.y -= 1
            else:
                self.rising = False

class Bowser(Enemy):
    def __init__(self, game, x, y):
        super().__init__(game, x, y)
        self.image = pygame.Surface((60, 60))
        self.image.fill(KOOPA_GREEN)
        # Spikes
        pygame.draw.polygon(self.image, WHITE, [(10, 0), (20, 10), (0, 10)])
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.hp = 5
        self.jump_timer = 0
        self.fire_timer = 0
        
    def update(self):
        self.vel_y += PLAYER_GRAV
        self.rect.y += self.vel_y
        
        # Vertical collision
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        for hit in hits:
            if self.vel_y > 0:
                self.rect.bottom = hit.rect.top
                self.vel_y = 0
                
        # Jump logic
        self.jump_timer += 1
        if self.jump_timer > 120:
            self.vel_y = -15
            self.jump_timer = 0
            
        # Fire logic
        self.fire_timer += 1
        if self.fire_timer > 200:
            Fireball(self.game, self.rect.centerx, self.rect.centery, -1)
            self.fire_timer = 0
            
    def stomp(self):
        # Cannot be stomped
        self.game.player.get_hit()
        
    def hit(self):
        self.hp -= 1
        if self.hp <= 0:
            self.kill()
            self.game.score += 5000

class PiranhaPlant(Enemy):
    def __init__(self, game, x, y):
        super().__init__(game, x, y)
        self.image.fill(MARIO_RED) # Red plant
        self.rect.y = y + 20
        self.start_y = y + 20
        self.end_y = y - 30
        self.speed = 1
        self.direction = -1
        self.wait_timer = 0
        
    def update(self):
        if self.wait_timer > 0:
            self.wait_timer -= 1
            return
            
        self.rect.y += self.speed * self.direction
        
        if self.rect.y <= self.end_y:
            self.direction = 1
            self.wait_timer = 60
        elif self.rect.y >= self.start_y:
            self.direction = -1
            self.wait_timer = 60
            
    def stomp(self):
        # Cannot be stomped
        self.game.player.get_hit()

class Star(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((30, 30))
        self.image.fill(COIN_YELLOW)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.vel_x = 2
        self.vel_y = -5
        self.game.all_sprites.add(self)
        self.game.items.add(self)
        
    def update(self):
        self.vel_y += PLAYER_GRAV
        self.rect.y += self.vel_y
        
        # Vertical collision
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        for hit in hits:
            if self.vel_y > 0:
                self.rect.bottom = hit.rect.top
                self.vel_y = -5 # Bounce high
                
        self.rect.x += self.vel_x
        
        # Horizontal collision
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        if hits:
            self.vel_x *= -1
            self.rect.x += self.vel_x

class Koopa(Enemy):
    def __init__(self, game, x, y):
        super().__init__(game, x, y)
        self.image.fill(KOOPA_GREEN)
        self.state = "walk"
        self.shell_speed = 0
        
    def update(self):
        if self.state == "walk":
            super().update()
        elif self.state == "shell":
            self.vel_y += PLAYER_GRAV
            self.rect.y += self.vel_y
            
            # Vertical collision
            hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
            for hit in hits:
                if self.vel_y > 0:
                    self.rect.bottom = hit.rect.top
                    self.vel_y = 0
                    
            self.rect.x += self.shell_speed
            
            # Horizontal collision
            hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
            if hits:
                self.shell_speed *= -1
                self.rect.x += self.shell_speed
                
            # Kill other enemies
            hits = pygame.sprite.spritecollide(self, self.game.enemies, False)
            for hit in hits:
                if hit != self:
                    hit.kill()
                    self.game.score += 100

    def stomp(self):
        if self.state == "walk":
            self.state = "shell"
            self.image = pygame.Surface((30, 20))
            self.image.fill(KOOPA_GREEN)
            self.rect = self.image.get_rect()
            self.rect.centerx = self.rect.centerx
            self.rect.bottom = self.rect.bottom
            self.shell_speed = 0
        elif self.state == "shell":
            if self.shell_speed == 0:
                # Kick
                if self.game.player.rect.centerx < self.rect.centerx:
                    self.shell_speed = 10
                else:
                    self.shell_speed = -10
            else:
                self.shell_speed = 0

class Mushroom(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((30, 30))
        self.image.fill(MARIO_RED)
        pygame.draw.circle(self.image, WHITE, (15, 15), 10)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.vel_x = 2
        self.vel_y = 0
        self.game.all_sprites.add(self)
        self.game.items.add(self)

    def update(self):
        self.vel_y += PLAYER_GRAV
        self.rect.y += self.vel_y
        
        # Vertical collision
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        for hit in hits:
            if self.vel_y > 0:
                self.rect.bottom = hit.rect.top
                self.vel_y = 0
                
        self.rect.x += self.vel_x
        
        # Horizontal collision
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        if hits:
            self.vel_x *= -1
            self.rect.x += self.vel_x

class FireFlower(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((30, 30))
        self.image.fill(ORANGE)
        pygame.draw.circle(self.image, WHITE, (15, 15), 10)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.vel_y = 0
        self.game.all_sprites.add(self)
        self.game.items.add(self)

    def update(self):
        self.vel_y += PLAYER_GRAV
        self.rect.y += self.vel_y
        
        # Vertical collision
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        for hit in hits:
            if self.vel_y > 0:
                self.rect.bottom = hit.rect.top
                self.vel_y = 0

class Fireball(pygame.sprite.Sprite):
    def __init__(self, game, x, y, direction):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((10, 10))
        self.image.fill(ORANGE)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.vel_x = direction * 10
        self.vel_y = 0
        self.game.all_sprites.add(self)
        self.game.fireballs.add(self)

    def update(self):
        self.vel_y += PLAYER_GRAV
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        
        # Bounce
        hits = pygame.sprite.spritecollide(self, self.game.platforms, False)
        if hits:
            if self.vel_y > 0:
                self.vel_y = -5
            else:
                self.kill()
                
        # Kill enemies
        hits = pygame.sprite.spritecollide(self, self.game.enemies, False)
        for hit in hits:
            self.kill()
            if isinstance(hit, Bowser):
                hit.hit()
            else:
                hit.kill()
                self.game.score += 100
                self.game.shake_timer = 5
                for i in range(4):
                    Particle(self.game, hit.rect.centerx, hit.rect.centery, WHITE)
            
        if self.rect.right < 0 or self.rect.left > self.game.level_width:
            self.kill()

class Coin(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image = pygame.Surface((20, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, COIN_YELLOW, (0, 0, 20, 30))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.vel_y = -10
        self.start_y = y
        self.game.all_sprites.add(self)

    def update(self):
        self.rect.y += self.vel_y
        self.vel_y += 1 # Gravity
        if self.rect.y > self.start_y - 20: # Disappear after bounce
            self.kill()

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.running = True
        self.score = 0
        self.coins = 0
        self.time = 400
        self.lives = STARTING_LIVES
        self.current_level = 0
        self.sound_manager = SoundManager()
        self.state = "menu" # menu, playing, gameover, editor
        self.editor_block = "G"
        self.shake_timer = 0

    def new(self):
        self.sound_manager.play_music()
        self.all_sprites = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.fireballs = pygame.sprite.Group()
        self.clouds = pygame.sprite.Group()
        self.camera_x = 0
        self.cutscene_timer = 0
        self.level_width = len(LEVELS[self.current_level][0]) * TILE_SIZE
        
        self.load_level()
        self.run()

    def load_level(self):
        level_data = LEVELS[self.current_level]
        for row, line in enumerate(level_data):
            for col, char in enumerate(line):
                x, y = col * TILE_SIZE, row * TILE_SIZE
                if char == "G":
                    b = Block(self, x, y, GROUND_BROWN, "ground")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "B":
                    b = Brick(self, x, y)
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "?":
                    b = QuestionBlock(self, x, y, "coin")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "M":
                    b = QuestionBlock(self, x, y, "mushroom")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "P":
                    b = Pipe(self, x, y, "body")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "T":
                    b = Pipe(self, x, y, "top")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "H":
                    b = Block(self, x, y, BROWN, "hard")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "E":
                    e = Enemy(self, x, y)
                    self.all_sprites.add(e)
                    self.enemies.add(e)
                elif char == "F":
                    # Flagpole (simplified)
                    b = Block(self, x, y, WHITE, "flag")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "f":
                    # Flag Top
                    b = Block(self, x, y, WHITE, "flag")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                    # Add Flag sprite
                    self.flag = Flag(self, x, y)
                    self.all_sprites.add(self.flag)
                elif char == "c":
                    # Castle Flag
                    self.castle_flag = CastleFlag(self, x, y)
                    self.all_sprites.add(self.castle_flag)
                elif char == "Z":
                    b = Bowser(self, x, y)
                    self.all_sprites.add(b)
                    self.enemies.add(b)
                elif char == "A":
                    b = Block(self, x, y, GOLD, "axe")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "R":
                    b = Block(self, x, y, PINK, "princess")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                elif char == "S":
                    b = Star(self, x, y)
                    self.all_sprites.add(b)
                    self.items.add(b)
                elif char == "L":
                    b = Block(self, x, y, RED, "lava")
                    self.all_sprites.add(b)
                    self.platforms.add(b)
                    
        # Add Clouds and Bushes
        for i in range(20):
            c = Cloud(self, random.randint(0, self.level_width), random.randint(50, 200))
            self.clouds.add(c)
        for i in range(10):
            Bush(self, random.randint(0, self.level_width), HEIGHT - 40)
            
        # Spawn player at start
        self.player = Player(self, 100, HEIGHT - 200)
        self.all_sprites.add(self.player)

    def run(self):
        self.playing = True
        while self.playing:
            self.clock.tick(FPS)
            self.events()
            if self.state == "playing":
                self.update()
                self.draw()
            elif self.state == "menu":
                self.draw_menu()
            elif self.state == "gameover":
                self.draw_gameover()
            elif self.state == "editor":
                self.editor_update()
                self.editor_draw()

    def draw_menu(self):
        self.screen.fill(SKY_BLUE)
        title = self.font.render("SUPER MARIO CLONE", True, WHITE)
        start = self.font.render("Press SPACE to Start", True, WHITE)
        editor = self.font.render("Press E for Level Editor", True, WHITE)
        self.screen.blit(title, (WIDTH/2 - title.get_width()/2, HEIGHT/3))
        self.screen.blit(start, (WIDTH/2 - start.get_width()/2, HEIGHT/2))
        self.screen.blit(editor, (WIDTH/2 - editor.get_width()/2, HEIGHT/2 + 40))
        pygame.display.flip()

    def draw_gameover(self):
        self.screen.fill(BLACK)
        title = self.font.render("GAME OVER", True, WHITE)
        restart = self.font.render("Press R to Restart", True, WHITE)
        self.screen.blit(title, (WIDTH/2 - title.get_width()/2, HEIGHT/3))
        self.screen.blit(restart, (WIDTH/2 - restart.get_width()/2, HEIGHT/2))
        pygame.display.flip()

    def editor_update(self):
        self.all_sprites.update()
        
    def editor_draw(self):
        self.screen.fill(SKY_BLUE)
        for sprite in self.all_sprites:
            self.screen.blit(sprite.image, (sprite.rect.x - self.camera_x, sprite.rect.y))
            
        # Draw grid
        for x in range(0, WIDTH, TILE_SIZE):
            pygame.draw.line(self.screen, WHITE, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, TILE_SIZE):
            pygame.draw.line(self.screen, WHITE, (0, y), (WIDTH, y))
            
        # Draw UI
        ui_text = self.font.render(f"Block: {self.editor_block} | Arrows: Move Cam | Click: Place", True, BLACK)
        self.screen.blit(ui_text, (10, 10))
        pygame.display.flip()

    def update(self):
        self.all_sprites.update()
        
        # Timer
        self.time -= 1 / FPS
        if self.time <= 0:
            self.playing = False
            
        if self.cutscene_timer > 0:
            self.cutscene_timer -= 1
            if self.cutscene_timer == 0 and self.player.cutscene_state == "hidden":
                self.playing = False
                self.current_level = (self.current_level + 1) % len(LEVELS)
                print("LEVEL CLEARED!")
        
        # Camera follow
        target_x = self.player.rect.centerx - WIDTH / 2
        if target_x > self.camera_x:
            self.camera_x = target_x
            
        # Clamp camera
        self.camera_x = min(self.camera_x, self.level_width - WIDTH)
        self.camera_x = max(0, self.camera_x)
            
        # Enemy collisions
        hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
        for hit in hits:
            if self.player.vel.y > 0 and self.player.rect.bottom < hit.rect.centery + 10:
                hit.stomp()
                self.player.vel.y = -10 # Bounce
                self.shake_timer = 5
                for i in range(4):
                    Particle(self, hit.rect.centerx, hit.rect.centery, WHITE)
            else:
                self.player.get_hit()
                
        # Item collisions
        hits = pygame.sprite.spritecollide(self.player, self.items, True)
        for hit in hits:
            if isinstance(hit, Mushroom):
                self.player.state = "big"
                self.score += 1000
                self.sound_manager.play('powerup')
            elif isinstance(hit, FireFlower):
                self.player.state = "fire"
                self.score += 1000
                self.sound_manager.play('powerup')
            elif isinstance(hit, Star):
                self.player.invincible = True
                self.player.invincible_timer = pygame.time.get_ticks()
                self.score += 1000
                self.sound_manager.play('powerup')
                
        # Win condition
        hits = pygame.sprite.spritecollide(self.player, self.platforms, False)
        for hit in hits:
            if isinstance(hit, Block) and hit.type == "flag":
                if not self.player.cutscene_state:
                    self.player.cutscene_state = "sliding"
                    self.player.vel.x = 0
                    self.player.vel.y = 0
                    self.player.rect.centerx = hit.rect.centerx
                    self.sound_manager.play('win')
                    if hasattr(self, 'flag'):
                        self.flag.sliding = True
                        self.flag.end_y = self.player.rect.bottom # Slide to player's feet? No, slide to bottom of pole.
                        # Pole bottom is usually ground.
                        # I'll just let it slide 10 blocks.
            elif isinstance(hit, Block) and hit.type == "axe":
                # Kill Bowser
                for enemy in self.enemies:
                    if isinstance(enemy, Bowser):
                        enemy.kill()
                self.score += 5000
                self.playing = False
                self.current_level = (self.current_level + 1) % len(LEVELS)
                print("LEVEL CLEARED!")
            elif isinstance(hit, Block) and hit.type == "lava":
                self.player.get_hit()


    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.playing = False
                self.running = False
            
            if self.state == "menu":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.state = "playing"
                        self.sound_manager.play('coin')
                    if event.key == pygame.K_e:
                        self.state = "editor"
                        self.new() # Load level for editing
                return
            
            if self.state == "editor":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = "menu"
                    if event.key == pygame.K_s:
                        # Save to console
                        print("LEVEL DATA:")
                        # Need to reconstruct level string from blocks
                        # This is hard because blocks are sprites.
                        # I'll just print "Editor not fully implemented for saving"
                        print("Saving not implemented yet.")
                    if event.key == pygame.K_1: self.editor_block = "G"
                    if event.key == pygame.K_2: self.editor_block = "B"
                    if event.key == pygame.K_3: self.editor_block = "?"
                    if event.key == pygame.K_4: self.editor_block = "E"
                    if event.key == pygame.K_RIGHT: self.camera_x += 20
                    if event.key == pygame.K_LEFT: self.camera_x -= 20
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = pygame.mouse.get_pos()
                    mx += self.camera_x
                    # Place block
                    x = (mx // TILE_SIZE) * TILE_SIZE
                    y = (my // TILE_SIZE) * TILE_SIZE
                    if self.editor_block == "G":
                        b = Block(self, x, y, GROUND_BROWN, "ground")
                        self.all_sprites.add(b)
                        self.platforms.add(b)
                    elif self.editor_block == "B":
                        b = Brick(self, x, y)
                        self.all_sprites.add(b)
                        self.platforms.add(b)
                    elif self.editor_block == "?":
                        b = QuestionBlock(self, x, y, "coin")
                        self.all_sprites.add(b)
                        self.platforms.add(b)
                    elif self.editor_block == "E":
                        e = Enemy(self, x, y)
                        self.all_sprites.add(e)
                        self.enemies.add(e)
                return

            if self.state == "gameover":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.state = "menu"
                        self.lives = STARTING_LIVES
                        self.score = 0
                        self.current_level = 0
                        self.new()
                return

            if self.player.cutscene_state:
                continue
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    self.player.jump()
                    self.sound_manager.play('jump')
                if event.key == pygame.K_x:
                    self.player.shoot()
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    self.player.cut_jump()


    def draw(self):
        self.screen.fill(SKY_BLUE)
        
        shake_x = 0
        shake_y = 0
        if self.shake_timer > 0:
            shake_x = random.randint(-5, 5)
            shake_y = random.randint(-5, 5)
            self.shake_timer -= 1
            
        # Draw Clouds
        for sprite in self.clouds:
            self.screen.blit(sprite.image, (sprite.rect.x - self.camera_x * 0.5 + shake_x, sprite.rect.y + shake_y))
            
        for sprite in self.all_sprites:
            self.screen.blit(sprite.image, (sprite.rect.x - self.camera_x + shake_x, sprite.rect.y + shake_y))
            
        # HUD
        score_text = self.font.render(f"MARIO", True, WHITE)
        score_val = self.font.render(f"{self.score:06}", True, WHITE)
        self.screen.blit(score_text, (20, 10))
        self.screen.blit(score_val, (20, 35))
        
        coins_text = self.font.render(f"COINS: {self.coins}", True, WHITE)
        self.screen.blit(coins_text, (200, 35))
        
        world_text = self.font.render(f"WORLD", True, WHITE)
        world_val = self.font.render(f"1-1", True, WHITE)
        self.screen.blit(world_text, (400, 10))
        self.screen.blit(world_val, (400, 35))
        
        time_text = self.font.render(f"TIME", True, WHITE)
        time_val = self.font.render(f"{int(self.time)}", True, WHITE)
        self.screen.blit(time_text, (600, 10))
        self.screen.blit(time_val, (600, 35))
        
        pygame.display.flip()

if __name__ == "__main__":
    print("Controls: Arrow Keys to Move, Space/Up to Jump")
    g = Game()
    while g.running:
        g.new()
    pygame.quit() 
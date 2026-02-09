import pygame
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from settings import *
from player import Player
from coin import Coin
from enemy import Enemy
from platform import Platform, MovingPlatform
from goal import Goal
from menu import Menu, ControlsMenu, CreditsScreen, GameOverScreen, VictoryScreen, PauseScreen

class Game:
    """Main game class with complete game loop and states"""
    
    def __init__(self):
        pygame.init()
        
        # Setup display
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Platformer - Professional Game")
        self.clock = pygame.time.Clock()
        
        # Sound manager (placeholder)
        self.sound_manager = SoundManager()
        
        # Game state
        self.state = STATE_MENU
        
        # Menu screens
        self.menu = Menu(self.screen)
        self.controls_menu = ControlsMenu(self.screen)
        self.credits_screen = CreditsScreen(self.screen)
        
        # Game data
        self.score = 0
        self.current_level = 1
        self.level_time = LEVEL_TIME_LIMIT
        self.start_time = 0
        
        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.goals = pygame.sprite.Group()
        
        # Player
        self.player = None
        
        # Level data
        self.level_data = self.load_level_data()
        
        # Background
        self.background = create_gradient_background(SCREEN_WIDTH, SCREEN_HEIGHT, SKY_BLUE, WHITE)
    
    def load_level_data(self):
        """Load level data for all levels"""
        return {
            1: self.create_level_1,
            2: self.create_level_2,
            3: self.create_level_3,
        }
    
    def create_level_1(self):
        """Create level 1 - Introduction"""
        self.score = 0
        self.level_time = LEVEL_TIME_LIMIT
        self.start_time = pygame.time.get_ticks()
        
        # Clear sprite groups
        self.all_sprites.empty()
        self.platforms.empty()
        self.coins.empty()
        self.enemies.empty()
        self.goals.empty()
        
        # Create player
        self.player = Player(50, SCREEN_HEIGHT - 150)
        self.player.set_sound_manager(self.sound_manager)
        self.all_sprites.add(self.player)
        
        # Ground platform
        ground = Platform(0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40, "ground")
        self.platforms.add(ground)
        self.all_sprites.add(ground)
        
        # Floating platforms
        platforms_data = [
            (200, 450, 150, 25, "grass"),
            (450, 350, 150, 25, "grass"),
            (100, 250, 120, 25, "grass"),
            (350, 180, 150, 25, "grass"),
            (600, 280, 100, 25, "wood"),
        ]
        
        for x, y, width, height, ptype in platforms_data:
            plat = Platform(x, y, width, height, ptype)
            self.platforms.add(plat)
            self.all_sprites.add(plat)
        
        # Moving platform
        moving_plat = MovingPlatform(500, 120, 100, 25, 80, 2, "horizontal", "wood")
        self.platforms.add(moving_plat)
        self.all_sprites.add(moving_plat)
        
        # Coins
        coins_data = [
            (250, 400), (500, 300), (150, 200), (400, 130),
            (550, 230), (700, 200), (300, 500), (650, 450)
        ]
        
        for x, y in coins_data:
            coin = Coin(x, y)
            self.coins.add(coin)
            self.all_sprites.add(coin)
        
        # Enemies
        enemies_data = [
            (300, SCREEN_HEIGHT - 80, 100, "goomba"),
            (500, SCREEN_HEIGHT - 80, 150, "goomba"),
            (400, 150, 80, "slime"),
        ]
        
        for x, y, distance, etype in enemies_data:
            enemy = Enemy(x, y, distance, etype)
            self.enemies.add(enemy)
            self.all_sprites.add(enemy)
        
        # Goal (flag)
        goal = Goal(SCREEN_WIDTH - 80, SCREEN_HEIGHT - 120)
        self.goals.add(goal)
        self.all_sprites.add(goal)
    
    def create_level_2(self):
        """Create level 2 - More challenging"""
        self.score = 0
        self.level_time = LEVEL_TIME_LIMIT + 30  # More time for harder level
        self.start_time = pygame.time.get_ticks()
        
        # Clear sprite groups
        self.all_sprites.empty()
        self.platforms.empty()
        self.coins.empty()
        self.enemies.empty()
        self.goals.empty()
        
        # Create player
        self.player = Player(50, SCREEN_HEIGHT - 150)
        self.player.set_sound_manager(self.sound_manager)
        self.all_sprites.add(self.player)
        
        # Ground with gaps
        ground_sections = [
            (0, SCREEN_HEIGHT - 40, 250, 40),
            (350, SCREEN_HEIGHT - 40, 450, 40),
        ]
        
        for x, y, width, height in ground_sections:
            ground = Platform(x, y, width, height, "stone")
            self.platforms.add(ground)
            self.all_sprites.add(ground)
        
        # Platforms
        platforms_data = [
            (150, 450, 100, 25, "stone"),
            (280, 380, 100, 25, "wood"),
            (450, 420, 120, 25, "grass"),
            (600, 350, 100, 25, "stone"),
            (500, 250, 100, 25, "wood"),
            (300, 200, 120, 25, "grass"),
            (100, 150, 100, 25, "stone"),
        ]
        
        for x, y, width, height, ptype in platforms_data:
            plat = Platform(x, y, width, height, ptype)
            self.platforms.add(plat)
            self.all_sprites.add(plat)
        
        # Moving platforms
        moving_plats = [
            (200, 300, 80, 25, 60, 1.5, "vertical", "wood"),
            (650, 180, 80, 25, 50, 2, "vertical", "grass"),
        ]
        
        for x, y, width, height, range_val, speed, axis, ptype in moving_plats:
            moving = MovingPlatform(x, y, width, height, range_val, speed, axis, ptype)
            self.platforms.add(moving)
            self.all_sprites.add(moving)
        
        # Coins
        coins_data = [
            (180, 400), (310, 330), (480, 370), (630, 300),
            (520, 200), (330, 150), (130, 100), (700, 250),
            (400, 500), (250, 250),
        ]
        
        for x, y in coins_data:
            coin = Coin(x, y)
            self.coins.add(coin)
            self.all_sprites.add(coin)
        
        # Enemies
        enemies_data = [
            (150, SCREEN_HEIGHT - 80, 80, "goomba"),
            (500, SCREEN_HEIGHT - 80, 120, "goomba"),
            (500, 200, 60, "slime"),
            (350, 150, 80, "goomba"),
            (650, 300, 50, "slime"),
        ]
        
        for x, y, distance, etype in enemies_data:
            enemy = Enemy(x, y, distance, etype)
            self.enemies.add(enemy)
            self.all_sprites.add(enemy)
        
        # Goal
        goal = Goal(SCREEN_WIDTH - 80, SCREEN_HEIGHT - 120)
        self.goals.add(goal)
        self.all_sprites.add(goal)
    
    def create_level_3(self):
        """Create level 3 - Final challenge"""
        self.score = 0
        self.level_time = LEVEL_TIME_LIMIT + 60  # Even more time
        self.start_time = pygame.time.get_ticks()
        
        # Clear sprite groups
        self.all_sprites.empty()
        self.platforms.empty()
        self.coins.empty()
        self.enemies.empty()
        self.goals.empty()
        
        # Create player
        self.player = Player(50, SCREEN_HEIGHT - 150)
        self.player.set_sound_manager(self.sound_manager)
        self.all_sprites.add(self.player)
        
        # Ground with lava pits
        ground_sections = [
            (0, SCREEN_HEIGHT - 40, 150, 40),
            (300, SCREEN_HEIGHT - 40, 200, 40),
            (650, SCREEN_HEIGHT - 40, 150, 40),
        ]
        
        for x, y, width, height in ground_sections:
            ground = Platform(x, y, width, height, "stone")
            self.platforms.add(ground)
            self.all_sprites.add(ground)
        
        # Lava platforms (dangerous)
        lava_plat = Platform(150, SCREEN_HEIGHT - 40, 150, 40, "lava")
        self.platforms.add(lava_plat)
        self.all_sprites.add(lava_plat)
        
        lava_plat2 = Platform(500, SCREEN_HEIGHT - 40, 150, 40, "lava")
        self.platforms.add(lava_plat2)
        self.all_sprites.add(lava_plat2)
        
        # Platforms
        platforms_data = [
            (50, 450, 80, 25, "stone"),
            (200, 400, 80, 25, "wood"),
            (350, 450, 80, 25, "stone"),
            (500, 400, 80, 25, "wood"),
            (650, 450, 80, 25, "stone"),
            (700, 350, 80, 25, "grass"),
            (600, 250, 100, 25, "wood"),
            (400, 180, 100, 25, "grass"),
            (200, 250, 100, 25, "wood"),
            (50, 180, 80, 25, "stone"),
            (300, 300, 80, 25, "grass"),
        ]
        
        for x, y, width, height, ptype in platforms_data:
            plat = Platform(x, y, width, height, ptype)
            self.platforms.add(plat)
            self.all_sprites.add(plat)
        
        # Moving platforms
        moving_plats = [
            (100, 350, 70, 25, 50, 2, "vertical", "wood"),
            (400, 400, 70, 25, 40, 1.5, "horizontal", "grass"),
            (550, 120, 70, 25, 60, 2, "vertical", "wood"),
        ]
        
        for x, y, width, height, range_val, speed, axis, ptype in moving_plats:
            moving = MovingPlatform(x, y, width, height, range_val, speed, axis, ptype)
            self.platforms.add(moving)
            self.all_sprites.add(moving)
        
        # Coins
        coins_data = [
            (70, 400), (230, 350), (230, 200), (380, 400),
            (530, 350), (530, 70), (430, 130), (230, 100),
            (80, 130), (330, 250), (680, 400), (730, 300),
        ]
        
        for x, y in coins_data:
            coin = Coin(x, y)
            self.coins.add(coin)
            self.all_sprites.add(coin)
        
        # Enemies
        enemies_data = [
            (50, SCREEN_HEIGHT - 80, 60, "goomba"),
            (350, SCREEN_HEIGHT - 80, 100, "goomba"),
            (650, SCREEN_HEIGHT - 80, 60, "goomba"),
            (200, 350, 40, "slime"),
            (500, 350, 40, "slime"),
            (400, 130, 60, "goomba"),
            (200, 200, 50, "slime"),
        ]
        
        for x, y, distance, etype in enemies_data:
            enemy = Enemy(x, y, distance, etype)
            self.enemies.add(enemy)
            self.all_sprites.add(enemy)
        
        # Goal
        goal = Goal(SCREEN_WIDTH - 60, SCREEN_HEIGHT - 120)
        self.goals.add(goal)
        self.all_sprites.add(goal)
    
    def run(self):
        """Main game loop"""
        running = True
        while running:
            self.clock.tick(FPS)
            
            if self.state == STATE_MENU:
                self.handle_menu_state()
            elif self.state == STATE_PLAYING:
                self.handle_playing_state()
            elif self.state == STATE_GAMEOVER:
                self.handle_gameover_state()
            elif self.state == STATE_VICTORY:
                self.handle_victory_state()
            elif self.state == STATE_PAUSED:
                self.handle_paused_state()
            
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()
    
    def handle_menu_state(self):
        """Handle menu state"""
        action = self.menu.draw()
        
        if action == "START_GAME":
            self.current_level = 1
            self.level_data[1]()
            self.state = STATE_PLAYING
        elif action == "CONTROLS":
            self.controls_result = self.controls_menu.draw()
            if self.controls_result == "QUIT":
                pygame.quit()
                sys.exit()
            elif self.controls_result == "BACK":
                self.state = STATE_MENU
        elif action == "CREDITS":
            self.credits_result = self.credits_screen.draw()
            if self.credits_result == "QUIT":
                pygame.quit()
                sys.exit()
            elif self.credits_result == "BACK":
                self.state = STATE_MENU
        elif action == "QUIT":
            pygame.quit()
            sys.exit()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    
    def handle_playing_state(self):
        """Handle playing state"""
        # Update timer
        elapsed_time = (pygame.time.get_ticks() - self.start_time) // 1000
        self.level_time = max(0, LEVEL_TIME_LIMIT + (self.current_level - 1) * 30 - elapsed_time)
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = STATE_PAUSED
                elif event.key == pygame.K_r:
                    # Restart level
                    self.level_data[self.current_level]()
                elif event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    if self.player.on_ground:
                        self.player.jump()
        
        # Update game objects
        self.all_sprites.update()
        
        # Check collisions
        self.check_platform_collisions()
        self.check_coin_collisions()
        self.check_enemy_collisions()
        self.check_goal_collisions()
        self.check_player_bounds()
        
        # Draw game
        self.draw_game()
        
        # Check win/lose conditions
        if self.player.health <= 0:
            self.state = STATE_GAMEOVER
            self.game_over_screen = GameOverScreen(self.screen, self.score)
        elif self.level_time <= 0:
            self.state = STATE_GAMEOVER
            self.game_over_screen = GameOverScreen(self.screen, self.score)
    
    def handle_paused_state(self):
        """Handle paused state"""
        self.pause_screen = PauseScreen(self.screen)
        action = self.pause_screen.draw()
        
        if action == "RESUME":
            self.state = STATE_PLAYING
        elif action == "RESTART":
            self.level_data[self.current_level]()
            self.state = STATE_PLAYING
        elif action == "MAIN_MENU":
            self.state = STATE_MENU
        elif action == "QUIT":
            pygame.quit()
            sys.exit()
    
    def handle_gameover_state(self):
        """Handle game over state"""
        action = self.game_over_screen.draw()
        
        if action == "TRY_AGAIN":
            self.level_data[self.current_level]()
            self.state = STATE_PLAYING
        elif action == "MAIN_MENU":
            self.state = STATE_MENU
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    
    def handle_victory_state(self):
        """Handle victory state"""
        self.victory_screen = VictoryScreen(self.screen, self.score, self.current_level)
        action = self.victory_screen.draw()
        
        if action == "NEXT_LEVEL":
            self.current_level += 1
            if self.current_level > MAX_LEVELS:
                # Game complete - show final victory
                self.score += self.level_time * 10  # Bonus for time
                self.current_level = 1
            self.level_data[self.current_level]()
            self.state = STATE_PLAYING
        elif action == "MAIN_MENU":
            self.state = STATE_MENU
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    
    def check_platform_collisions(self):
        """Check and handle platform collisions"""
        collisions = pygame.sprite.spritecollide(self.player, self.platforms, False)
        
        for platform in collisions:
            # Only check if platform is not one-way (handled separately)
            if hasattr(platform, 'platform_type') and platform.platform_type == "lava":
                # Lava platform - damage player
                self.player.take_damage()
            
            # Check from above
            if self.player.velocity_y > 0 and self.player.rect.bottom < platform.rect.bottom:
                if (self.player.rect.bottom - self.player.velocity_y) <= platform.rect.top + 10:
                    self.player.rect.bottom = platform.rect.top
                    self.player.velocity_y = 0
                    self.player.on_ground = True
            
            # Check from below
            elif self.player.velocity_y < 0 and self.player.rect.top > platform.rect.top:
                if (self.player.rect.top - self.player.velocity_y) >= platform.rect.bottom - 10:
                    self.player.rect.top = platform.rect.bottom
                    self.player.velocity_y = 0
            
            # Check from sides
            elif self.player.velocity_x != 0:
                if self.player.rect.colliderect(platform.rect):
                    if self.player.velocity_x > 0:
                        self.player.rect.right = platform.rect.left
                    elif self.player.velocity_x < 0:
                        self.player.rect.left = platform.rect.right
    
    def check_coin_collisions(self):
        """Check coin collection"""
        collected = pygame.sprite.spritecollide(self.player, self.coins, False)
        for coin in collected:
            if coin.collect():
                self.score += COIN_VALUE
    
    def check_enemy_collisions(self):
        """Check enemy collisions"""
        for enemy in self.enemies:
            result = enemy.check_collision(self.player)
            if result == "kill":
                # Player killed enemy
                self.score += 50
                enemy.die()
            elif result == "die":
                # Player took damage
                self.player.take_damage()
    
    def check_goal_collisions(self):
        """Check if player reached the goal"""
        for goal in self.goals:
            if goal.check_collision(self.player):
                # Level complete
                self.score += 100 + self.level_time * 10  # Bonus points
                self.state = STATE_VICTORY
                self.victory_screen = VictoryScreen(self.screen, self.score, self.current_level)
    
    def check_player_bounds(self):
        """Check if player fell off screen"""
        if self.player.rect.top > SCREEN_HEIGHT:
            self.player.health = 0
    
    def draw_game(self):
        """Draw the game"""
        # Draw background
        self.screen.blit(self.background, (0, 0))
        
        # Draw all sprites
        self.all_sprites.draw(self.screen)
        
        # Draw UI
        self.draw_ui()
    
    def draw_ui(self):
        """Draw game UI"""
        # Score
        score_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_MEDIUM)
        score_text = score_font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (UI_MARGIN, UI_MARGIN))
        
        # Level
        level_text = score_font.render(f"Level: {self.current_level}", True, BLACK)
        level_rect = level_text.get_rect(topright=(SCREEN_WIDTH - UI_MARGIN, UI_MARGIN))
        self.screen.blit(level_text, level_rect)
        
        # Timer
        timer_color = GREEN if self.level_time > 30 else RED if self.level_time > 10 else (255, 0, 0)
        timer_text = score_font.render(f"Time: {self.level_time}", True, timer_color)
        timer_rect = timer_text.get_rect(center=(SCREEN_WIDTH // 2, UI_MARGIN))
        self.screen.blit(timer_text, timer_rect)
        
        # Health bar
        health_x = UI_MARGIN
        health_y = UI_MARGIN + 40
        self.player.draw_health_bar(self.screen, health_x, health_y)
        
        # Coins collected
        coins_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_SMALL)
        coins_text = coins_font.render(f"Coins: {self.score // COIN_VALUE}", True, BLACK)
        self.screen.blit(coins_text, (UI_MARGIN, health_y + UI_BAR_HEIGHT + 10))


if __name__ == "__main__":
    game = Game()
    game.run()

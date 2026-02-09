import pygame
import sys
from settings import *

class Menu:
    """Main menu screen"""
    
    def __init__(self, screen):
        self.screen = screen
        self.options = ["START GAME", "CONTROLS", "CREDITS", "QUIT"]
        self.selected = 0
        self.title_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_TITLE, bold=True)
        self.font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_MEDIUM)
        self.small_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_SMALL)
        self.hover_sound_played = False
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw background gradient
        bg = create_gradient_background(SCREEN_WIDTH, SCREEN_HEIGHT, DARK_BLUE, SKY_BLUE)
        self.screen.blit(bg, (0, 0))
        
        # Draw title
        title_shadow = self.title_font.render("PLATFORMER", True, BLACK)
        title = self.title_font.render("PLATFORMER", True, UI_ACCENT)
        
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 120))
        shadow_rect = title_rect.copy()
        shadow_rect.x += 4
        shadow_rect.y += 4
        
        self.screen.blit(title_shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
        # Draw subtitle
        subtitle = self.small_font.render("A Professional Platformer Game", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 180))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Draw options
        for i, option in enumerate(self.options):
            color = WHITE if i == self.selected else GREY
            text = self.font.render(option, True, color)
            rect = text.get_rect(center=(SCREEN_WIDTH // 2, 320 + i * 60))
            
            # Draw selection indicator
            if i == self.selected:
                indicator = pygame.font.SysFont("Arial", 24).render("►", True, UI_ACCENT)
                indicator_rect = indicator.get_rect(right=rect.left - 15, centery=rect.centery)
                self.screen.blit(indicator, indicator_rect)
            
            self.screen.blit(text, rect)
        
        # Draw version info
        version = self.small_font.render("v1.0.0", True, (100, 100, 100))
        version_rect = version.get_rect(bottomright=(SCREEN_WIDTH - 20, SCREEN_HEIGHT - 20))
        self.screen.blit(version, version_rect)
        
        return self.handle_input()
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected = (self.selected - 1) % len(self.options)
                    self.hover_sound_played = False
                elif event.key == pygame.K_DOWN:
                    self.selected = (self.selected + 1) % len(self.options)
                    self.hover_sound_played = False
                elif event.key == pygame.K_RETURN:
                    return self.options[self.selected].replace(" ", "_").upper()
        return None

class ControlsMenu:
    """Controls information screen"""
    
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_MEDIUM)
        self.small_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_SMALL)
        self.title_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_LARGE, bold=True)
        
        self.controls = [
            ("← →", "Move Left/Right"),
            ("SPACE / ↑", "Jump"),
            ("ENTER", "Select / Confirm"),
            ("ESC", "Pause / Back to Menu"),
            ("R", "Restart Level"),
        ]
    
    def draw(self):
        self.screen.fill(BLACK)
        
        bg = create_gradient_background(SCREEN_WIDTH, SCREEN_HEIGHT, DARK_BLUE, (50, 50, 80))
        self.screen.blit(bg, (0, 0))
        
        # Draw title
        title = self.title_font.render("CONTROLS", True, UI_ACCENT)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        # Draw controls
        start_y = 180
        for i, (key, action) in enumerate(self.controls):
            key_text = self.font.render(key, True, YELLOW)
            action_text = self.font.render(action, True, WHITE)
            
            key_rect = key_text.get_rect(center=(SCREEN_WIDTH // 2 - 80, start_y + i * 60))
            action_rect = action_text.get_rect(left=key_rect.right + 40, centery=key_rect.centery)
            
            self.screen.blit(key_text, key_rect)
            self.screen.blit(action_text, action_rect)
        
        # Draw back instruction
        back_text = self.small_font.render("Press ESC to go back", True, GREY)
        back_rect = back_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60))
        self.screen.blit(back_text, back_rect)
        
        return self.handle_input()
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "BACK"
        return None

class CreditsScreen:
    """Credits screen"""
    
    def __init__(self, screen):
        self.screen = screen
        self.title_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_LARGE, bold=True)
        self.font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_MEDIUM)
        self.small_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_SMALL)
        
        self.credits = [
            ("DEVELOPMENT", ["Game Design & Programming"]),
            ("", []),
            ("SPECIAL THANKS", ["All Beta Testers"]),
        ]
    
    def draw(self):
        self.screen.fill(BLACK)
        
        bg = create_gradient_background(SCREEN_WIDTH, SCREEN_HEIGHT, (20, 20, 40), (40, 40, 60))
        self.screen.blit(bg, (0, 0))
        
        # Draw title
        title = self.title_font.render("CREDITS", True, UI_ACCENT)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        # Draw credits
        start_y = 180
        for category, names in self.credits:
            if category:
                cat_text = self.font.render(category, True, YELLOW)
                cat_rect = cat_text.get_rect(center=(SCREEN_WIDTH // 2, start_y))
                self.screen.blit(cat_text, cat_rect)
                start_y += 40
            
            for name in names:
                name_text = self.small_font.render(name, True, WHITE)
                name_rect = name_text.get_rect(center=(SCREEN_WIDTH // 2, start_y))
                self.screen.blit(name_text, name_rect)
                start_y += 35
            
            start_y += 20
        
        # Draw back instruction
        back_text = self.small_font.render("Press ESC to go back", True, GREY)
        back_rect = back_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60))
        self.screen.blit(back_text, back_rect)
        
        return self.handle_input()
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "BACK"
        return None

class GameOverScreen:
    """Game over screen"""
    
    def __init__(self, screen, score=0):
        self.screen = screen
        self.options = ["TRY AGAIN", "MAIN MENU"]
        self.selected = 0
        self.score = score
        self.title_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_LARGE, bold=True)
        self.font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_MEDIUM)
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Red gradient background
        bg = create_gradient_background(SCREEN_WIDTH, SCREEN_HEIGHT, (100, 0, 0), BLACK)
        self.screen.blit(bg, (0, 0))
        
        # Draw title
        title = self.title_font.render("GAME OVER", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 120))
        
        # Add shadow
        title_shadow = self.title_font.render("GAME OVER", True, BLACK)
        shadow_rect = title_rect.copy()
        shadow_rect.x += 4
        shadow_rect.y += 4
        
        self.screen.blit(title_shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
        # Draw score
        score_text = self.font.render(f"Final Score: {self.score}", True, YELLOW)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(score_text, score_rect)
        
        # Draw options
        for i, option in enumerate(self.options):
            color = WHITE if i == self.selected else GREY
            text = self.font.render(option, True, color)
            rect = text.get_rect(center=(SCREEN_WIDTH // 2, 350 + i * 60))
            
            if i == self.selected:
                indicator = pygame.font.SysFont("Arial", 24).render("►", True, UI_ACCENT)
                indicator_rect = indicator.get_rect(right=rect.left - 15, centery=rect.centery)
                self.screen.blit(indicator, indicator_rect)
            
            self.screen.blit(text, rect)
        
        return self.handle_input()
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected = (self.selected - 1) % len(self.options)
                elif event.key == pygame.K_DOWN:
                    self.selected = (self.selected + 1) % len(self.options)
                elif event.key == pygame.K_RETURN:
                    return self.options[self.selected].replace(" ", "_").upper()
        return None

class VictoryScreen:
    """Victory screen"""
    
    def __init__(self, screen, score=0, level=1):
        self.screen = screen
        self.options = ["NEXT LEVEL", "MAIN MENU"]
        self.selected = 0
        self.score = score
        self.level = level
        self.title_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_LARGE, bold=True)
        self.font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_MEDIUM)
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Gold/Green gradient background
        bg = create_gradient_background(SCREEN_WIDTH, SCREEN_HEIGHT, GREEN, (20, 60, 20))
        self.screen.blit(bg, (0, 0))
        
        # Draw title
        title = self.title_font.render("VICTORY!", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        
        # Add glow effect
        for i in range(3):
            glow = self.title_font.render("VICTORY!", True, (255, 215, 0, 100 - i * 30))
            glow_rect = title_rect.copy()
            glow_rect.x -= i * 2
            glow_rect.y -= i * 2
            glow_rect.inflate_ip(i * 4, i * 4)
            self.screen.blit(glow, glow_rect)
        
        self.screen.blit(title, title_rect)
        
        # Draw level completed
        level_text = self.font.render(f"Level {self.level} Completed!", True, WHITE)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, 180))
        self.screen.blit(level_text, level_rect)
        
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, YELLOW)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 230))
        self.screen.blit(score_text, score_rect)
        
        # Draw options
        for i, option in enumerate(self.options):
            color = WHITE if i == self.selected else GREY
            text = self.font.render(option, True, color)
            rect = text.get_rect(center=(SCREEN_WIDTH // 2, 350 + i * 60))
            
            if i == self.selected:
                indicator = pygame.font.SysFont("Arial", 24).render("►", True, YELLOW)
                indicator_rect = indicator.get_rect(right=rect.left - 15, centery=rect.centery)
                self.screen.blit(indicator, indicator_rect)
            
            self.screen.blit(text, rect)
        
        return self.handle_input()
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected = (self.selected - 1) % len(self.options)
                elif event.key == pygame.K_DOWN:
                    self.selected = (self.selected + 1) % len(self.options)
                elif event.key == pygame.K_RETURN:
                    return self.options[self.selected].replace(" ", "_").upper()
        return None

class PauseScreen:
    """Pause screen"""
    
    def __init__(self, screen):
        self.screen = screen
        self.options = ["RESUME", "RESTART", "MAIN MENU"]
        self.selected = 0
        self.title_font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_LARGE, bold=True)
        self.font = pygame.font.SysFont(FONT_TITLE, FONT_SIZE_MEDIUM)
    
    def draw(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        # Draw title
        title = self.title_font.render("PAUSED", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        # Draw options
        for i, option in enumerate(self.options):
            color = WHITE if i == self.selected else GREY
            text = self.font.render(option, True, color)
            rect = text.get_rect(center=(SCREEN_WIDTH // 2, 280 + i * 50))
            
            if i == self.selected:
                indicator = pygame.font.SysFont("Arial", 24).render("►", True, UI_ACCENT)
                indicator_rect = indicator.get_rect(right=rect.left - 15, centery=rect.centery)
                self.screen.blit(indicator, indicator_rect)
            
            self.screen.blit(text, rect)
        
        return self.handle_input()
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "RESUME"
                elif event.key == pygame.K_UP:
                    self.selected = (self.selected - 1) % len(self.options)
                elif event.key == pygame.K_DOWN:
                    self.selected = (self.selected + 1) % len(self.options)
                elif event.key == pygame.K_RETURN:
                    return self.options[self.selected].replace(" ", "_").upper()
        return None

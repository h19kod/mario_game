import os
import math
import pygame

# ========== SCREEN & TIMING ===========
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
LEVEL_TIME_LIMIT = 120
FPS = 60
MAX_LEVELS = 3

# ========== COLORS ===========
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 30, 30)
GREEN = (50, 205, 50)
BLUE = (50, 150, 255)
YELLOW = (255, 215, 0)
DARK_BLUE = (10, 20, 60)
SKY_BLUE = (135, 206, 235)
GREY = (160, 160, 160)
UI_ACCENT = (255, 100, 50)
DIRT_BROWN = (120, 70, 20)
GRASS_GREEN = (80, 160, 60)
STONE_GRAY = (150, 150, 150)

# ========== PLAYER ===========
PLAYER_WIDTH = 40
PLAYER_HEIGHT = 60
PLAYER_SPEED = 5
JUMP_POWER = -12
GRAVITY = 0.6
MAX_HEALTH = 5
INVINCIBILITY_DURATION = 1500  # ms

# ========== ENEMY ===========
ENEMY_WIDTH = 40
ENEMY_HEIGHT = 40
ENEMY_SPEED = 2
ENEMY_PATROL_DISTANCE = 100

# ========== COIN ===========
COIN_SIZE = 28
COIN_ANIMATION_SPEED = 0.12
COIN_VALUE = 1

# ========== GOAL ===========
GOAL_WIDTH = 60
GOAL_HEIGHT = 80

# ========== UI ===========
UI_BAR_WIDTH = 250
UI_BAR_HEIGHT = 25
UI_PADDING = 15
UI_MARGIN = 25
UI_BUTTON_WIDTH = 200
UI_BUTTON_HEIGHT = 50

# ========== FONTS & ANIMATION ===========
FONT_TITLE = "Arial"
FONT_SIZE_TITLE = 80
FONT_SIZE_LARGE = 56
FONT_SIZE_MEDIUM = 42
FONT_SIZE_SMALL = 28
FONT_SIZE_UI = 22
FONT_SIZE_TINY = 16

ANIMATION_IDLE = "idle"
ANIMATION_RUN = "run"
ANIMATION_JUMP = "jump"
ANIMATION_FALL = "fall"
ANIMATION_HURT = "hurt"
ANIMATION_DEATH = "death"

# ========== GAME STATES ===========
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAMEOVER = "gameover"
STATE_VICTORY = "victory"

# ========== ASSETS ===========
ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
MUSIC_DIR = os.path.join(ASSETS_DIR, "music")

# ========== SOUND MANAGER (minimal) ===========
class SoundManager:
    def __init__(self):
        try:
            pygame.mixer.init()
        except Exception:
            pass
        self.sounds = {}
        self.music_playing = False
        self.music_volume = 0.5
        self.sfx_volume = 0.5

    def load_sound(self, name, path):
        try:
            self.sounds[name] = pygame.mixer.Sound(path)
            self.sounds[name].set_volume(self.sfx_volume)
        except Exception:
            self.sounds[name] = None

    def load_music(self, path):
        try:
            pygame.mixer.music.load(path)
        except Exception:
            pass

    def play_sound(self, name):
        if name in self.sounds and self.sounds[name]:
            try:
                self.sounds[name].play()
            except Exception:
                pass

    def play_music(self, loop=-1):
        try:
            pygame.mixer.music.play(loop)
            self.music_playing = True
        except Exception:
            pass

    def stop_music(self):
        try:
            pygame.mixer.music.stop()
            self.music_playing = False
        except Exception:
            pass

    def set_music_volume(self, volume):
        self.music_volume = max(0.0, min(1.0, volume))
        try:
            pygame.mixer.music.set_volume(self.music_volume)
        except Exception:
            pass

    def set_sfx_volume(self, volume):
        self.sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            if sound:
                try:
                    sound.set_volume(self.sfx_volume)
                except Exception:
                    pass

# ========== HELPER FUNCTIONS ===========
def load_image(path, width, height, convert_alpha=True):
    try:
        full_path = os.path.join(os.getcwd(), path)
        if convert_alpha:
            image = pygame.image.load(full_path).convert_alpha()
        else:
            image = pygame.image.load(full_path).convert()
        image = pygame.transform.scale(image, (width, height))
        return image
    except Exception:
        fallback = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(fallback, (50, 50, 50), (0, 0, width, height))
        pygame.draw.rect(fallback, (100, 100, 100), (0, 0, width, height), 2)
        return fallback

def create_gradient_background(width, height, color1, color2):
    surface = pygame.Surface((width, height))
    for y in range(height):
        ratio = y / max(1, height)
        r = int(color1[0] + (color2[0] - color1[0]) * ratio)
        g = int(color1[1] + (color2[1] - color1[1]) * ratio)
        b = int(color1[2] + (color2[2] - color1[2]) * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (width, y))
    return surface

def create_filled_rect(width, height, color, border_color=None, border_width=3, rounded=False):
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    if rounded:
        pygame.draw.rect(surface, color, (0, 0, width, height), border_radius=10)
        if border_color:
            pygame.draw.rect(surface, border_color, (0, 0, width, height), border_width, border_radius=10)
    else:
        pygame.draw.rect(surface, color, (0, 0, width, height))
        if border_color:
            pygame.draw.rect(surface, border_color, (0, 0, width, height), border_width)
    return surface

def draw_text_with_shadow(surface, text, font, color, x, y, shadow_offset=2, shadow_color=BLACK):
    try:
        shadow = font.render(text, True, shadow_color)
        shadow_rect = shadow.get_rect(topleft=(x + shadow_offset, y + shadow_offset))
        surface.blit(shadow, shadow_rect)
        main = font.render(text, True, color)
        main_rect = main.get_rect(topleft=(x, y))
        surface.blit(main, main_rect)
        return main_rect
    except Exception:
        return pygame.Rect(x, y, 0, 0)

def draw_text_with_glow(surface, text, font, color, x, y, glow_radius=5, glow_color=WHITE):
    try:
        glow = font.render(text, True, glow_color)
        for i in range(glow_radius, 0, -1):
            alpha = max(1, 50 // i)
            glow_surface = glow.copy()
            glow_surface.set_alpha(alpha)
            glow_rect = glow_surface.get_rect(center=(x + glow_surface.get_width()//2, y + glow_surface.get_height()//2))
            surface.blit(glow_surface, glow_rect)
        main = font.render(text, True, color)
        main_rect = main.get_rect(topleft=(x, y))
        surface.blit(main, main_rect)
        return main_rect
    except Exception:
        return pygame.Rect(x, y, 0, 0)

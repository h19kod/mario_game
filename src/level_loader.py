import pygame
from settings import *
from player import Player
from platform import Platform
from enemy import Enemy
from coin import Coin

class LevelLoader:
    def __init__(self, filename):
        self.filename = filename
        self.level_data = []
        self.width = 0
        self.height = 0

    def load(self):
        try:
            with open(self.filename, 'r') as f:
                lines = f.readlines()
                self.height = len(lines)
                self.width = len(lines[0].strip()) * TILE_SIZE

                platforms = pygame.sprite.Group()
                enemies = pygame.sprite.Group()
                coins = pygame.sprite.Group()
                all_sprites = pygame.sprite.Group()

                player = None

                for row_index, line in enumerate(lines):
                    for col_index, char in enumerate(line.strip()):
                        x = col_index * TILE_SIZE
                        y = row_index * TILE_SIZE

                        if char == 'x':
                            plat = Platform(x, y, TILE_SIZE, TILE_SIZE)
                            platforms.add(plat)
                            all_sprites.add(plat)
                        elif char == 'p':
                            player = Player(x, y)
                        elif char == 'e':
                            enemy = Enemy(x, y, TILE_SIZE)
                            enemies.add(enemy)
                            all_sprites.add(enemy)
                        elif char == 'c':
                            coin = Coin(x, y)
                            coins.add(coin)
                            all_sprites.add(coin)

                return all_sprites, platforms, enemies, coins, player, self.width, self.height
        except FileNotFoundError:
            print("Level file not found")
            return None, None, None, None, None, 0, 0
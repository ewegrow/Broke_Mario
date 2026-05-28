# generator.py
import pygame
import random
from sprites import Platform, Coin, Enemy, Item 

class LevelGenerator:
    def __init__(self):
        self.platforms = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.items = pygame.sprite.Group() 
        
        self.last_x = 50
        self.last_y = 500
        self.platforms.add(Platform(self.last_x, self.last_y, 200, 20))
        
    def spawn_next(self):
        self.last_x += random.randint(120, 220)
        self.last_y += random.randint(-100, 100)
        self.last_y = max(150, min(self.last_y, 550))
        
        width = random.randint(120, 200)
        new_plat = Platform(self.last_x, self.last_y, width, 20)
        self.platforms.add(new_plat)
        
        if random.random() < 0.3:
            self.coins.add(Coin(new_plat.rect.centerx, new_plat.rect.top - 40))
            
        if random.random() < 0.4:
            self.enemies.add(Enemy(new_plat))
            
        elif random.random() < 0.15:
            item_type = random.choice(["heart", "shield"])
            self.items.add(Item(new_plat.rect.centerx, new_plat.rect.top - 40, item_type))
        
    def update(self, camera_diff):
        self.last_x -= camera_diff
        
        for group in [self.platforms, self.coins, self.enemies, self.items]:
            for sprite in list(group):
                if sprite.rect.right < -200:
                    sprite.kill()

        while self.last_x < 1000:
            self.spawn_next()

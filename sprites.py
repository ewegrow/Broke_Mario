
import pygame
import math
import array
import random
from settings import *


def generate_retro_sound(sound_type):
    sample_rate = 22050
    duration = 0.15 if sound_type in ["jump", "shoot", "dash"] else 0.25
    num_samples = int(sample_rate * duration)
    buf = array.array('h', [0] * num_samples)
    for i in range(num_samples):
        t = i / sample_rate
        if sound_type == "jump":
            freq = 150 + (t * 1200)
            val = math.sin(2 * math.pi * freq * t)
        elif sound_type == "coin":
            freq = 900 if t < 0.08 else 1400
            val = math.sin(2 * math.pi * freq * t)
        elif sound_type == "shoot":
            freq = max(100, 800 - (t * 2000))
            val = math.sin(2 * math.pi * freq * t)
        elif sound_type == "dash":
            freq = 300 + random.randint(-50, 50)
            val = math.sin(2 * math.pi * freq * t) * (1.0 if random.random() > 0.5 else -1.0)
        elif sound_type == "hurt":
            freq = max(60, 200 - (t * 500))
            val = math.sin(2 * math.pi * freq * t)
        elif sound_type == "heal":
            freq = 400 + (t * 600)
            val = math.sin(2 * math.pi * freq * t)
        volume = 1.0 - (i / num_samples)
        buf[i] = int(val * 8000 * volume)
    return pygame.mixer.Sound(buffer=buf)

def create_player_texture(color=None):

    surf = pygame.Surface((30, 50), pygame.SRCALPHA)
    surf.fill((0, 0, 0, 0))
    

    pygame.draw.rect(surf, (184, 115, 51), (3, 18, 24, 22), border_radius=4)

    pygame.draw.rect(surf, (0, 255, 100), (12, 24, 6, 6), border_radius=1)
 
    pygame.draw.rect(surf, (100, 50, 20), (5, 40, 7, 10))
    pygame.draw.rect(surf, (100, 50, 20), (18, 40, 7, 10))
    
  
    pygame.draw.circle(surf, (240, 240, 240), (15, 12), 12)

    pygame.draw.circle(surf, (100, 220, 255), (15, 12), 9)
    

    pygame.draw.polygon(surf, (40, 40, 40), [(8, 6), (11, 3), (12, 7)])
    pygame.draw.polygon(surf, (40, 40, 40), [(22, 6), (19, 3), (18, 7)])
    

    pygame.draw.rect(surf, (255, 255, 0), (10, 10, 3, 3))
    pygame.draw.rect(surf, (255, 255, 0), (17, 10, 3, 3))

    pygame.draw.rect(surf, (139, 69, 19), (0, 28, 4, 8), border_radius=2)
    
    return surf


def create_platform_texture(w, h):
    surf = pygame.Surface((w, h))
    surf.fill((139, 69, 19))
    for x in range(0, w, 16):
        for y in range(6, h, 8):
            if (x + y) % 3 == 0:
                pygame.draw.rect(surf, (105, 53, 14), (x, y, 4, 4))
    pygame.draw.rect(surf, (34, 139, 34), (0, 0, w, 6))
    for x in range(0, w, 8):
        if x % 3 == 0:
            pygame.draw.rect(surf, (50, 205, 50), (x, 5, 4, 3))
    return surf

def create_coin_texture():
    surf = pygame.Surface((20, 20), pygame.SRCALPHA)
    pygame.draw.circle(surf, (218, 165, 32), (10, 10), 10)
    pygame.draw.circle(surf, (255, 215, 0), (10, 10), 8)
    pygame.draw.circle(surf, (255, 255, 150), (7, 7), 2)
    return surf

def create_slime_texture():
    surf = pygame.Surface((32, 20), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, (34, 177, 76), (0, 4, 32, 16))
    pygame.draw.ellipse(surf, (181, 230, 29), (4, 6, 24, 10))
    pygame.draw.circle(surf, (0, 0, 0), (10, 12), 2)
    pygame.draw.circle(surf, (0, 0, 0), (22, 12), 2)
    return surf

def create_bullet_texture():
    surf = pygame.Surface((12, 6), pygame.SRCALPHA)
    pygame.draw.rect(surf, (255, 100, 100), (0, 0, 12, 6), border_radius=3)
    pygame.draw.rect(surf, (255, 255, 255), (2, 1, 8, 4), border_radius=2)
    return surf

def create_item_texture(item_type):
    surf = pygame.Surface((24, 24), pygame.SRCALPHA)
    if item_type == "heart":
        pygame.draw.polygon(surf, (255, 0, 0), [(12, 22), (2, 10), (7, 4), (12, 8), (17, 4), (22, 10)])
    elif item_type == "shield":
        pygame.draw.polygon(surf, (30, 144, 255), [(12, 2), (22, 6), (19, 16), (12, 22), (5, 16), (2, 6)])
        pygame.draw.polygon(surf, (173, 216, 230), [(12, 5), (19, 8), (17, 15), (12, 19), (7, 15), (5, 8)])
    return surf


class Particle(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        size = random.randint(3, 6)
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.dx = random.uniform(-3, 3)
        self.dy = random.uniform(-5, -1)
        self.lifetime = random.randint(20, 40)

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
        self.dy += 0.1
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()
        self.image = create_bullet_texture()
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 12 * direction

    def update(self):
        self.rect.x += self.speed
        if self.rect.right < 0 or self.rect.left > WIDTH:
            self.kill()

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = create_platform_texture(w, h)
        self.rect = self.image.get_rect(topleft=(x, y))

class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = create_coin_texture()
        self.rect = self.image.get_rect(center=(x, y))
        self.base_y = y
        self.animation_offset = math.sin(x)

    def update_animation(self):
        time = pygame.time.get_ticks() * 0.005
        self.rect.centery = self.base_y + int(math.sin(time + self.animation_offset) * 5)

class Item(pygame.sprite.Sprite):
    def __init__(self, x, y, item_type):
        super().__init__()
        self.type = item_type
        self.image = create_item_texture(item_type)
        self.rect = self.image.get_rect(center=(x, y))
        self.base_y = y
        self.animation_offset = math.sin(x)

    def update_animation(self):
        time = pygame.time.get_ticks() * 0.007
        self.rect.centery = self.base_y + int(math.sin(time + self.animation_offset) * 4)

class Enemy(pygame.sprite.Sprite):
    def __init__(self, platform):
        super().__init__()
        self.image = create_slime_texture()
        self.platform = platform
        x = random.randint(platform.rect.left + 10, max(platform.rect.left + 11, platform.rect.right - 42))
        y = platform.rect.top - 20
        self.rect = self.image.get_rect(topleft=(x, y))
        self.direction = random.choice([-1, 1])
        self.base_speed = random.uniform(1.0, 2.0)

    def update_movement(self, difficulty_multiplier):
        self.rect.x += self.direction * (self.base_speed * difficulty_multiplier)
        if self.rect.left <= self.platform.rect.left or self.rect.right >= self.platform.rect.right:
            self.direction *= -1

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, skin_color=(70, 130, 180)):
        super().__init__()
        self.image = create_player_texture(skin_color)
        self.raw_image = self.image.copy()
        self.rect = self.image.get_rect(topleft=(x, y))
        self.vy = 0
        self.score = 0
        self.coins_collected = 0
        self.on_ground = False
        self.is_alive = True
        self.facing_direction = 1
        

        self.hp = 3
        self.has_shield = False
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.invulnerable_timer = 0
        
        self.coyote_timer = 0       
        self.jump_buffer_timer = 0  
        
        self.snd_jump = generate_retro_sound("jump")
        self.snd_coin = generate_retro_sound("coin")
        self.snd_shoot = generate_retro_sound("shoot")
        self.snd_dash = generate_retro_sound("dash")
        self.snd_hurt = generate_retro_sound("hurt")
        self.snd_heal = generate_retro_sound("heal")

    def update(self, platforms, coins, items, enemies, particle_group, bullet_group):
        if not self.is_alive: return


        if self.jump_buffer_timer > 0: self.jump_buffer_timer -= 1
        if self.dash_cooldown > 0: self.dash_cooldown -= 1
        if self.invulnerable_timer > 0: self.invulnerable_timer -= 1
        
        if not self.on_ground: self.coyote_timer += 1
        else: self.coyote_timer = 0


        self.image = self.raw_image.copy()
        if self.has_shield:
            pygame.draw.rect(self.image, (30, 144, 255), (0, 0, 30, 50), width=2, border_radius=4)
        elif self.invulnerable_timer > 0 and (self.invulnerable_timer // 4) % 2 == 0:
            self.image.set_alpha(100)


        if self.dash_timer > 0:
            self.dash_timer -= 1
            dx = 15 * self.facing_direction
            self.vy = 0 

            particle_group.add(Particle(self.rect.centerx, self.rect.centery, (173, 216, 230)))
        else:
            keys = pygame.key.get_pressed()
            dx = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * PLAYER_SPEED
            if dx > 0: self.facing_direction = 1
            elif dx < 0: self.facing_direction = -1
            self.vy += GRAVITY


        self.rect.x += dx
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if dx > 0: self.rect.right = plat.rect.left
                elif dx < 0: self.rect.left = plat.rect.right


        if self.dash_timer == 0:
            self.rect.y += self.vy
            for plat in platforms:
                if self.rect.colliderect(plat.rect):
                    if self.vy > 0:
                        self.rect.bottom = plat.rect.top
                        self.vy = 0
                        self.on_ground = True
                    elif self.vy < 0:
                        self.rect.top = plat.rect.bottom
                        self.vy = 0

        if self.jump_buffer_timer > 0 and (self.on_ground or self.coyote_timer < 6) and self.dash_timer == 0:
            self.execute_jump()

        for coin in coins:
            if self.rect.colliderect(coin.rect):
                self.coins_collected += 1
                self.score += COIN_BONUS
                self.snd_coin.play()
                for _ in range(12):
                    particle_group.add(Particle(coin.rect.centerx, coin.rect.centery, (255, 215, 0)))
                coin.kill()


        for it in items:
            if self.rect.colliderect(it.rect):
                if it.type == "heart" and self.hp < 3:
                    self.hp += 1
                    self.snd_heal.play()
                    it.kill()
                elif it.type == "shield" and not self.has_shield:
                    self.has_shield = True
                    self.snd_heal.play()
                    it.kill()


        for enemy in enemies:
            if self.rect.colliderect(enemy.rect):

                if (self.vy > 0 and self.rect.bottom <= enemy.rect.top + 15) or self.dash_timer > 0:
                    for _ in range(15):
                        particle_group.add(Particle(enemy.rect.centerx, enemy.rect.centery, (50, 205, 50)))
                    enemy.kill()
                    if self.dash_timer == 0:
                        self.vy = JUMP_POWER / 1.2
                        self.snd_jump.play()
                    self.score += 100
                else:

                    if self.invulnerable_timer == 0 and self.dash_timer == 0:
                        if self.has_shield:
                            self.has_shield = False
                            self.invulnerable_timer = 45
                            self.snd_hurt.play()
                        else:
                            self.hp -= 1
                            self.snd_hurt.play()
                            if self.hp <= 0:
                                self.is_alive = False
                            else:
                                self.invulnerable_timer = 60 

    def jump_request(self):
        self.jump_buffer_timer = 10

    def execute_jump(self):
        self.vy = JUMP_POWER
        self.on_ground = False
        self.coyote_timer = 99
        self.jump_buffer_timer = 0
        self.snd_jump.play()

    def shoot(self, bullet_group):
        if self.is_alive and self.dash_timer == 0:
            bx = self.rect.right if self.facing_direction == 1 else self.rect.left
            by = self.rect.centery - 5
            bullet_group.add(Bullet(bx, by, self.facing_direction))
            self.snd_shoot.play()

    def dash(self):
        if self.is_alive and self.dash_cooldown == 0:
            self.dash_timer = 12
            self.dash_cooldown = 45
            self.snd_dash.play()



import pygame
import sys
from settings import *
from sprites import Player, Particle
from generator import LevelGenerator
from database import init_db, save_score, get_top_scores

pygame.init()
pygame.mixer.init()
pygame.font.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Нищее Марио")
clock = pygame.time.Clock()
init_db()

font = pygame.font.SysFont("Arial", 36)
big_font = pygame.font.SysFont("Arial", 64, bold=True)
small_font = pygame.font.SysFont("Arial", 28)

game_state = "MENU"

player = None
level_gen = None
particles = pygame.sprite.Group()
bullets = pygame.sprite.Group()

camera_x = 0
top_scores = []
score_saved = False
difficulty_multiplier = 1.0

player_name = ""
max_name_length = 12

def reset_game():
    global player, level_gen, camera_x, score_saved, difficulty_multiplier, particles, bullets, player_name
    player = Player(100, 400)
    level_gen = LevelGenerator()
    particles.empty()
    bullets.empty() 
    for _ in range(10):
        level_gen.spawn_next()
    camera_x = 0
    score_saved = False
    difficulty_multiplier = 1.0
    player_name = "" 

def draw_background(surface):
    color_top = (25, 25, 112)
    color_bottom = (135, 206, 250)
    for y in range(0, HEIGHT, 8):
        lerp_ratio = y / HEIGHT
        r = int(color_top[0] + (color_bottom[0] - color_top[0]) * lerp_ratio)
        g = int(color_top[1] + (color_bottom[1] - color_top[1]) * lerp_ratio)
        b = int(color_top[2] + (color_bottom[2] - color_top[2]) * lerp_ratio)
        pygame.draw.rect(surface, (r, g, b), (0, y, WIDTH, 8))

def draw_button(surface, text, cx, cy, w, h, hover):
    color = (80, 200, 120) if hover else (50, 150, 90)
    rect = pygame.Rect(cx - w//2, cy - h//2, w, h)
    pygame.draw.rect(surface, (0, 0, 0), (rect.x+4, rect.y+4, w, h), border_radius=6)
    pygame.draw.rect(surface, color, rect, border_radius=6)
    pygame.draw.rect(surface, (255, 255, 255), rect, width=2, border_radius=6)
    
    btn_text = font.render(text, True, (255, 255, 255))
    surface.blit(btn_text, (cx - btn_text.get_width()//2, cy - btn_text.get_height()//2))
    return rect

running = True
while running:
    clock.tick(FPS)
    mouse_pos = pygame.mouse.get_pos()
    
    play_btn_rect = pygame.Rect(WIDTH//2 - 100, 260, 200, 50)
    exit_btn_rect = pygame.Rect(WIDTH//2 - 100, 340, 200, 50)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if game_state == "MENU":
                if play_btn_rect.collidepoint(mouse_pos):
                    reset_game()
                    game_state = "PLAYING"
                elif exit_btn_rect.collidepoint(mouse_pos):
                    running = False
                    
        if event.type == pygame.KEYDOWN:
            if game_state == "PLAYING":
                if event.key == pygame.K_SPACE:
                    player.jump_request()
                elif event.key == pygame.K_f: 
                    player.shoot(bullets)
                elif event.key == pygame.K_LSHIFT:  
                    player.dash() 
            
            elif game_state == "GAME_OVER":
                if not score_saved:
                    if event.key == pygame.K_RETURN:
                        if player_name.strip() == "":
                            player_name = "Данила Колбасенко"
                        save_score(player_name, player.score)
                        top_scores = get_top_scores()
                        score_saved = True
                    elif event.key == pygame.K_BACKSPACE:
                        player_name = player_name[:-1]
                    else:
                        if len(player_name) < max_name_length and event.unicode.isalnum() or event.key == pygame.K_SPACE:
                            if len(player_name) < max_name_length:
                                player_name += event.unicode
                else:
                    if event.key == pygame.K_r: 
                        game_state = "MENU"

    if game_state == "PLAYING":

        player.update(
            level_gen.platforms, 
            level_gen.coins, 
            level_gen.items, 
            level_gen.enemies, 
            particles, 
            bullets
        )

        
        difficulty_multiplier = 1.0 + (player.score // 500) * 0.25
        
        for coin in level_gen.coins:
            coin.update_animation()
        for it in level_gen.items:
            it.update_animation()
        for enemy in level_gen.enemies:
            enemy.update_movement(difficulty_multiplier)
            

        bullets.update()
        particles.update()
        
     
        for bullet in bullets:
            hit_enemies = pygame.sprite.spritecollide(bullet, level_gen.enemies, True)
            if hit_enemies:
                bullet.kill() 
                for enemy in hit_enemies:
                    player.score += 50 
                    for _ in range(15):
                        particles.add(Particle(enemy.rect.centerx, enemy.rect.centery, (50, 205, 50)))

        
        diff = 0
        if player.rect.x > WIDTH / 2:
            diff = player.rect.x - WIDTH / 2
            player.rect.x = WIDTH / 2
            camera_x += diff
            player.score += int(diff // 10)

            for plat in level_gen.platforms: 
                plat.rect.x -= diff
            for coin in level_gen.coins: 
                coin.rect.x -= diff
            for enemy in level_gen.enemies: 
                enemy.rect.x -= diff
            for it in level_gen.items: 
                it.rect.x -= diff
            for part in particles: 
                part.rect.x -= diff
            for bullet in bullets: 
                bullet.rect.x -= diff


        level_gen.update(diff)

        if player.rect.top > HEIGHT or not player.is_alive:
            game_state = "GAME_OVER"

  
    draw_background(screen)
    
    if game_state == "MENU":
        title = big_font.render("Нищее Марио", True, (255, 215, 0))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        
        draw_button(screen, "Играть", WIDTH//2, 285, 200, 50, play_btn_rect.collidepoint(mouse_pos))
        draw_button(screen, "Выход", WIDTH//2, 365, 200, 50, exit_btn_rect.collidepoint(mouse_pos))
        
    elif game_state == "PLAYING":
        level_gen.items.draw(screen) 
        level_gen.coins.draw(screen)
        level_gen.enemies.draw(screen)
        level_gen.platforms.draw(screen)
        bullets.draw(screen)
        particles.draw(screen)
        
        
        if player.has_shield and player.is_alive:
            
            pygame.draw.circle(screen, (0, 255, 255), player.rect.center, 35, width=2)
            
        screen.blit(player.image, player.rect)
        
        
        shadow_text = font.render(f"Очки: {player.score}", True, (0, 0, 0))
        score_text = font.render(f"Очки: {player.score}", True, (255, 255, 255))
        screen.blit(shadow_text, (22, 22))
        screen.blit(score_text, (20, 20))
        
      
        start_x = 20
        start_y = 65
        for i in range(3):
            heart_rect = pygame.Rect(start_x + i * 35, start_y, 24, 22)
            if i < player.hp:
             
                pygame.draw.rect(screen, (255, 0, 0), (heart_rect.x + 4, heart_rect.y, 6, 4))
                pygame.draw.rect(screen, (255, 0, 0), (heart_rect.x + 14, heart_rect.y, 6, 4))
                pygame.draw.rect(screen, (255, 0, 0), (heart_rect.x, heart_rect.y + 4, 24, 8))
                pygame.draw.rect(screen, (255, 0, 0), (heart_rect.x + 2, heart_rect.y + 12, 20, 4))
                pygame.draw.rect(screen, (255, 0, 0), (heart_rect.x + 6, heart_rect.y + 16, 12, 4))
                pygame.draw.rect(screen, (255, 0, 0), (heart_rect.x + 10, heart_rect.y + 20, 4, 2))

                pygame.draw.rect(screen, (255, 255, 255), (heart_rect.x + 4, heart_rect.y + 4, 2, 2))
            else:
             
                pygame.draw.rect(screen, (80, 80, 80), (heart_rect.x + 4, heart_rect.y, 6, 2))
                pygame.draw.rect(screen, (80, 80, 80), (heart_rect.x + 14, heart_rect.y, 6, 2))
                pygame.draw.rect(screen, (80, 80, 80), (heart_rect.x, heart_rect.y + 4, 2, 8))
                pygame.draw.rect(screen, (80, 80, 80), (heart_rect.x + 22, heart_rect.y + 4, 2, 8))
                pygame.draw.rect(screen, (80, 80, 80), (heart_rect.x + 2, heart_rect.y + 12, 2, 2))
                pygame.draw.rect(screen, (80, 80, 80), (heart_rect.x + 20, heart_rect.y + 12, 2, 2))
                pygame.draw.rect(screen, (80, 80, 80), (heart_rect.x + 4, heart_rect.y + 14, 2, 2))
                pygame.draw.rect(screen, (80, 80, 80), (heart_rect.x + 18, heart_rect.y + 14, 2, 2))
                pygame.draw.rect(screen, (80, 80, 80), (heart_rect.x + 6, heart_rect.y + 16, 12, 2))
        
     
        lvl_num = int(1 + (player.score // 500))
        diff_text = small_font.render(f"Уровень угрозы: {lvl_num}", True, (255, 100, 100) if lvl_num > 1 else (255, 255, 255))
        screen.blit(diff_text, (WIDTH - diff_text.get_width() - 20, 20))

        
    elif game_state == "GAME_OVER":
        title_text = big_font.render("ИГРА ОКОНЧЕНА", True, (255, 50, 50))
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 40))
        
        your_score_text = font.render(f"Ваш результат: {player.score}", True, (255, 255, 255))
        screen.blit(your_score_text, (WIDTH // 2 - your_score_text.get_width() // 2, 110))
        
        if not score_saved:

            input_label = font.render("Введите ваше имя:", True, (255, 255, 255))
            screen.blit(input_label, (WIDTH // 2 - input_label.get_width() // 2, 190))
            
            input_box = pygame.Rect(WIDTH // 2 - 150, 240, 300, 45)
            pygame.draw.rect(screen, (30, 30, 30), input_box, border_radius=4)
            pygame.draw.rect(screen, (255, 255, 255), input_box, width=2, border_radius=4)
            

            name_surface = font.render(player_name + ("|" if pygame.time.get_ticks() % 1000 < 500 else ""), True, (100, 255, 100))
            screen.blit(name_surface, (WIDTH // 2 - name_surface.get_width() // 2, 243))
            
            hint_text = small_font.render("Нажмите [ ENTER ] для сохранения", True, (200, 200, 200))
            screen.blit(hint_text, (WIDTH // 2 - hint_text.get_width() // 2, 300))
        else:

            table_title = font.render("ТОП-5 РЕКОРДОВ:", True, (255, 215, 0))
            screen.blit(table_title, (WIDTH // 2 - table_title.get_width() // 2, 180))
            
            for i, (name, score) in enumerate(top_scores):
                score_line = small_font.render(f"{i+1}. {name} — {score}", True, (255, 255, 255))
                screen.blit(score_line, (WIDTH // 2 - score_line.get_width() // 2, 230 + i * 38))
                
            restart_text = small_font.render("Нажмите [ R ] для выхода в меню", True, (100, 255, 100))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, 520))

    pygame.display.flip()

pygame.quit()
sys.exit()

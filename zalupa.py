import pygame
import random
import sys
import os
import math

# Базовая директория скрипта (чтобы ассеты находились независимо от cwd)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Инициализация
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((1000, 600))
pygame.display.set_caption("МОРГ ПРОТИВ НАВАЛЬНОГО")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 72)
small_font = pygame.font.Font(None, 24)

# Глобальное время для анимаций
global_time = 0

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
PURPLE = (150, 0, 255)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
SKY_BLUE = (135, 206, 235)
CLOUD_COLOR = (255, 255, 255)
ORANGE = (255, 165, 0)
DARK_RED = (139, 0, 0)

# Константы физики
GRAVITY = 0.6
JUMP_POWER = -14
MOVE_SPEED = 7
TERMINAL_VELOCITY = 18

# ========== ЗАГРУЗКА ЗВУКОВ ==========
def load_sound(filename, volume=0.5, loop=False):
    try:
        for ext in ['.mp3', '.wav', '.ogg']:
            path = os.path.join(BASE_DIR, filename + ext)
            if os.path.exists(path):
                sound = pygame.mixer.Sound(path)
                sound.set_volume(volume)
                return sound
        return None
    except Exception:
        return None

# Загружаем звуки
jump_sound = load_sound("пиу", 0.4)  # ПИУ для прыжка!
hit_sound = load_sound("ой", 0.7)
win_sound = load_sound("ура", 0.8)
navalny_sound = load_sound("навальный", 0.5)
death_sound = load_sound("зомбенавальный", 0.7)
egg_sound = load_sound("яйца", 0.3)  # Фоновый звук яйца.mp3

# Фоновая музыка (яйца.mp3)
if egg_sound:
    egg_sound.play(-1)  # -1 = бесконечный цикл

# Загрузка изображений
def load_image(filename, default_size=(60, 60)):
    try:
        for ext in ['.png', '.jpg', '.jpeg']:
            path = os.path.join(BASE_DIR, filename + ext)
            if os.path.exists(path):
                img = pygame.image.load(path)
                return pygame.transform.scale(img, default_size)
        surf = pygame.Surface(default_size)
        surf.fill(YELLOW)
        text = font.render(filename[:8], True, BLACK)
        surf.blit(text, (10, 20))
        return surf
    except:
        surf = pygame.Surface(default_size)
        surf.fill(RED)
        return surf

# Загружаем картинки
navalniy_img = load_image("navalniy", (55, 55))
burger_img = load_image("burger", (45, 45))
morg_img = load_image("morg", (55, 65))
coin_img = load_image("coin", (35, 35))

# Класс игрока
class Morg:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 55, 65)
        self.image = morg_img
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.facing_right = True
        
        self.health = 3
        self.max_health = 3
        self.coins = 0
        self.score = 0
        self.invincible = 0
        self.burger_power = 0
        self.damage_cooldown = 0
        
        self.animation_frame = 0
        self.walk_animation_speed = 0.2
        
        self.jump_buffer = 0
        
        self.last_damage_source = None
    
    def update(self, platforms):
        # Буфер прыжка
        if self.jump_buffer > 0:
            self.jump_buffer -= 1
            if self.on_ground:
                self.vel_y = JUMP_POWER
                # 🎵 ПИУ для прыжка!
                if jump_sound:
                    jump_sound.play()
                self.jump_buffer = 0
        
        # Гравитация
        self.vel_y += GRAVITY
        if self.vel_y > TERMINAL_VELOCITY:
            self.vel_y = TERMINAL_VELOCITY
        
        # Движение по X
        self.rect.x += self.vel_x
        
        # Коллизии по X
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_x > 0:
                    self.rect.right = platform.rect.left
                elif self.vel_x < 0:
                    self.rect.left = platform.rect.right
        
        # Движение по Y
        self.rect.y += self.vel_y
        self.on_ground = False
        
        # Коллизии по Y
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.on_ground = True
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0
        
        # Границы экрана
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > 5000:  # ЕЩЁ БОЛЬШЕ КАРТА - 5000!
            self.rect.right = 5000
        
        # Анимация
        if abs(self.vel_x) > 0 and self.on_ground:
            self.animation_frame += self.walk_animation_speed
        
        # Неуязвимость
        if self.invincible > 0:
            self.invincible -= 1
        
        if self.damage_cooldown > 0:
            self.damage_cooldown -= 1
    
    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_POWER
            # 🎵 ПИУ для прыжка!
            if jump_sound:
                jump_sound.play()
            return True
        else:
            self.jump_buffer = 10
            return False
    
    def draw(self, camera_x):
        # Мигание при неуязвимости
        if self.invincible > 0 and self.invincible % 6 < 3:
            return
        
        draw_rect = self.rect.copy()
        draw_rect.x -= camera_x
        
        img_copy = self.image.copy()
        if not self.facing_right:
            img_copy = pygame.transform.flip(img_copy, True, False)
        screen.blit(img_copy, draw_rect)
        
        # Сила бургера
        if self.burger_power > 0:
            pulse = int(5 + math.sin(global_time * 0.1) * 3)
            pygame.draw.circle(screen, YELLOW, draw_rect.center, 40 + pulse, 3)
            self.burger_power -= 1
        
        # Здоровье сердечками
        for i in range(self.max_health):
            x = draw_rect.x + i * 20
            y = draw_rect.y - 15
            if i < self.health:
                pygame.draw.circle(screen, RED, (x, y), 7)
                pygame.draw.circle(screen, WHITE, (x, y), 7, 2)
            else:
                pygame.draw.circle(screen, GRAY, (x, y), 7)
                pygame.draw.circle(screen, DARK_RED, (x, y), 7, 2)
    
    def take_damage(self, source_x):
        if self.invincible <= 0 and self.burger_power <= 0 and self.damage_cooldown <= 0:
            self.health -= 1
            self.invincible = 90
            self.damage_cooldown = 20
            
            # Отбрасывание
            if self.rect.centerx < source_x:
                self.rect.x -= 120
                self.vel_x = -10
            else:
                self.rect.x += 120
                self.vel_x = 10
            self.vel_y = -10
            
            return True
        return False

# Класс врага
class ZombieNavalniy:
    def __init__(self, x, y, patrol_range=200):
        self.image = navalniy_img
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.start_x = x
        self.direction = 1
        self.speed = random.uniform(2.0, 3.0)
        self.move_range = patrol_range
        
        self.vel_y = 0
        self.on_ground = False
        
        self.alive = True
        self.death_timer = 0
        self.attack_cooldown = 0
        
        self.spawn_sound_played = False
    
    def update(self, platforms, player):
        if not self.alive:
            self.death_timer -= 1
            return
        
        # Звук при появлении
        if not self.spawn_sound_played and navalny_sound:
            navalny_sound.play()
            self.spawn_sound_played = True
        
        # Движение к игроку
        if player and abs(player.rect.centerx - self.rect.centerx) < 400:
            if player.rect.centerx > self.rect.centerx:
                self.direction = 1
                self.rect.x += self.speed * 1.5
            else:
                self.direction = -1
                self.rect.x += self.speed * 1.5 * -1
        else:
            # Патрулирование
            self.rect.x += self.direction * self.speed
            if self.rect.x < self.start_x - self.move_range:
                self.rect.x = self.start_x - self.move_range
                self.direction = 1
            elif self.rect.x > self.start_x + self.move_range:
                self.rect.x = self.start_x + self.move_range
                self.direction = -1
        
        # Гравитация
        self.vel_y += GRAVITY
        self.rect.y += self.vel_y
        
        # Коллизии
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.on_ground = True
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0
    
    def draw(self, camera_x):
        if self.alive:
            draw_rect = self.rect.copy()
            draw_rect.x -= camera_x
            
            img_copy = self.image.copy()
            if self.direction == -1:
                img_copy = pygame.transform.flip(img_copy, True, False)
            
            screen.blit(img_copy, draw_rect)
        else:
            if self.death_timer > 0:
                draw_rect = self.rect.copy()
                draw_rect.x -= camera_x
                alpha = int(255 * (self.death_timer / 60))
                img_copy = self.image.copy()
                img_copy.set_alpha(alpha)
                screen.blit(img_copy, draw_rect)

# Класс бургера
class Burger:
    def __init__(self, x, y):
        self.image = burger_img
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.start_y = y
        self.bob = 0
        self.collected = False
    
    def update(self):
        self.bob += 0.1
        self.rect.y = self.start_y + int(math.sin(self.bob) * 10)
    
    def draw(self, camera_x):
        if not self.collected:
            draw_rect = self.rect.copy()
            draw_rect.x -= camera_x
            screen.blit(self.image, draw_rect)

# Класс монетки
class Coin:
    def __init__(self, x, y):
        self.image = coin_img
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.start_y = y
        self.bob = random.uniform(0, 3)
        self.collected = False
    
    def update(self):
        self.bob += 0.2
        self.rect.y = self.start_y + int(math.sin(self.bob) * 8)
    
    def draw(self, camera_x):
        if not self.collected:
            draw_rect = self.rect.copy()
            draw_rect.x -= camera_x
            angle = math.sin(self.bob) * 20
            rotated = pygame.transform.rotate(self.image, angle)
            new_rect = rotated.get_rect(center=draw_rect.center)
            screen.blit(rotated, new_rect)

# Класс платформы
class Platform:
    def __init__(self, x, y, width, height, color=BROWN):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
    
    def draw(self, camera_x):
        draw_rect = self.rect.copy()
        draw_rect.x -= camera_x
        if -100 < draw_rect.x < 1100:
            pygame.draw.rect(screen, self.color, draw_rect)
            pygame.draw.rect(screen, (100, 50, 0), draw_rect, 3)

# Класс облака
class Cloud:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = random.uniform(0.1, 0.3)
    
    def update(self):
        self.x -= self.speed
        if self.x < -100:
            self.x = 1100
    
    def draw(self):
        pygame.draw.ellipse(screen, CLOUD_COLOR, (self.x, self.y, 80, 40))
        pygame.draw.ellipse(screen, CLOUD_COLOR, (self.x + 40, self.y - 20, 70, 40))

# ========== СОЗДАНИЕ ОГРОМНЕЙШЕЙ КАРТЫ ==========
def create_giant_level():
    platforms = []
    
    # ЗЕМЛЯ - 5000 пикселей!
    for i in range(0, 5000, 200):
        platforms.append(Platform(i, 550, 200, 50, (100, 70, 40)))
    
    # ОСНОВНЫЕ ПЛАТФОРМЫ
    platform_data = [
        # Старт
        (200, 500, 100), (350, 450, 150), (550, 400, 100), (700, 350, 200),
        
        # Лес 1
        (1000, 500, 100), (1150, 450, 80), (1300, 400, 120), (1450, 350, 100),
        (1600, 300, 150), (1800, 400, 80), (1950, 450, 100),
        
        # Лес 2
        (2200, 500, 80), (2350, 450, 80), (2500, 400, 80), (2650, 350, 80),
        (2800, 300, 80), (2950, 250, 80), (3100, 200, 80),
        
        # Сложная зона
        (3300, 500, 60), (3400, 450, 60), (3500, 400, 60), (3600, 350, 60),
        (3700, 300, 60), (3800, 250, 60), (3900, 200, 60), (4000, 150, 60),
        
        # Финальный забег
        (4200, 500, 80), (4350, 450, 80), (4500, 400, 80), (4650, 350, 80),
        
        # ФИНИШ!
        (4850, 200, 100, (218, 165, 32)),
    ]
    
    for data in platform_data:
        if len(data) == 4:
            x, y, w, color = data
            platforms.append(Platform(x, y, w, 20, color))
        else:
            x, y, w = data
            platforms.append(Platform(x, y, w, 20))
    
    # ДОПОЛНИТЕЛЬНЫЕ ПЛАТФОРМЫ
    for i in range(20):
        x = random.randint(800, 4800)
        y = random.randint(200, 500)
        w = random.randint(60, 120)
        platforms.append(Platform(x, y, w, 20, (random.randint(100, 160), random.randint(50, 100), 20)))
    
    # МНОГО ВРАГОВ!
    enemies = []
    enemy_positions = []
    
    # Генерируем 30 врагов!
    for i in range(30):
        x = random.randint(300, 4800)
        y = random.randint(200, 500)
        enemy_positions.append((x, y))
    
    # Добавляем фиксированных врагов на важных точках
    fixed_positions = [
        (250, 450), (400, 400), (600, 350), (750, 300),
        (1100, 400), (1350, 350), (1550, 250), (1850, 400),
        (2250, 450), (2400, 400), (2550, 350), (2700, 300),
        (2900, 200), (3150, 150), (3350, 450), (3450, 400),
        (3550, 350), (3650, 300), (3750, 250), (3850, 200),
        (3950, 150), (4250, 450), (4400, 400), (4550, 350),
        (4700, 300), (4800, 250),
    ]
    
    for x, y in fixed_positions:
        enemies.append(ZombieNavalniy(x, y, random.randint(150, 250)))
    
    # МАЛО БУРГЕРОВ - всего 4 на всю карту!
    burgers = [
        Burger(380, 380),      # Старт
        Burger(1800, 350),     # Середина
        Burger(3200, 150),     # Сложная зона
        Burger(4500, 350),     # Перед финишем
    ]
    
    # Монетки
    coins = []
    for i in range(100):  # 100 монет!
        x = random.randint(200, 4900)
        y = random.randint(100, 500)
        coins.append(Coin(x, y))
    
    return platforms, enemies, burgers, coins

# Инициализация
level_platforms, level_enemies, level_burgers, level_coins = create_giant_level()
morg = Morg(50, 500)
clouds = [Cloud(random.randint(0, 1100), random.randint(50, 200)) for _ in range(10)]

game_state = "menu"
camera_x = 0
level_width = 5000  # КАРТА 5000 ПИКСЕЛЕЙ!

# Частицы
particles = []

def create_particles(x, y, color, count=20):
    for _ in range(count):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(4, 10)
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed - 3
        particles.append({
            'x': x, 'y': y,
            'vx': vx, 'vy': vy,
            'color': color,
            'life': 45,
            'max_life': 45
        })

# Основной цикл
running = True
while running:
    global_time += 1
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.KEYDOWN:
            if game_state == "menu":
                if event.key == pygame.K_SPACE:
                    game_state = "game"
                    morg = Morg(50, 500)
                    level_platforms, level_enemies, level_burgers, level_coins = create_giant_level()
            
            elif game_state == "game_over" or game_state == "win":
                if event.key == pygame.K_SPACE:
                    game_state = "menu"
                    if egg_sound:
                        egg_sound.stop()  # Останавливаем яйца
                        egg_sound.play(-1)  # И снова играем
                if event.key == pygame.K_r:
                    game_state = "game"
                    morg = Morg(50, 500)
                    level_platforms, level_enemies, level_burgers, level_coins = create_giant_level()
            
            elif game_state == "game":
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP or event.key == pygame.K_w:
                    morg.jump()  # ПИУ!
                if event.key == pygame.K_r:
                    morg = Morg(50, 500)
                    level_platforms, level_enemies, level_burgers, level_coins = create_giant_level()
    
    if game_state == "game":
        # Управление
        keys = pygame.key.get_pressed()
        
        morg.vel_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            morg.vel_x = -MOVE_SPEED
            morg.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            morg.vel_x = MOVE_SPEED
            morg.facing_right = True
        
        # Дополнительная проверка прыжка
        if keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]:
            if morg.on_ground and morg.vel_y == 0:
                morg.jump()  # ПИУ!
        
        # Камера
        camera_x = morg.rect.centerx - 500
        camera_x = max(0, min(camera_x, level_width - 1000))
        
        # Обновление
        morg.update(level_platforms)
        
        for enemy in level_enemies[:]:
            enemy.update(level_platforms, morg)
            if not enemy.alive and enemy.death_timer <= 0:
                level_enemies.remove(enemy)
        
        for burger in level_burgers:
            burger.update()
        
        for coin in level_coins:
            coin.update()
        
        for cloud in clouds:
            cloud.update()
        
        # Бой
        for enemy in level_enemies:
            if enemy.alive and morg.rect.colliderect(enemy.rect):
                if morg.vel_y > 0 and morg.rect.bottom < enemy.rect.centery + 20:
                    # Убиваем врага
                    enemy.alive = False
                    enemy.death_timer = 60
                    morg.vel_y = JUMP_POWER * 0.7
                    morg.score += 100
                    create_particles(enemy.rect.centerx, enemy.rect.centery, RED, 20)
                    if hit_sound:
                        hit_sound.play()
                else:
                    # Получаем урон
                    if morg.take_damage(enemy.rect.centerx):
                        create_particles(morg.rect.centerx, morg.rect.centery, WHITE, 30)
                        enemy.attack_cooldown = 40
        
        # Сбор бургеров
        for burger in level_burgers[:]:
            if not burger.collected and morg.rect.colliderect(burger.rect):
                burger.collected = True
                morg.burger_power = 300
                morg.health = min(morg.health + 1, morg.max_health)
                morg.score += 50
                create_particles(burger.rect.centerx, burger.rect.centery, YELLOW, 30)
                level_burgers.remove(burger)
        
        # Сбор монеток
        for coin in level_coins[:]:
            if not coin.collected and morg.rect.colliderect(coin.rect):
                coin.collected = True
                morg.coins += 1
                morg.score += 10
                create_particles(coin.rect.centerx, coin.rect.centery, YELLOW, 15)
                level_coins.remove(coin)
        
        # Смерть
        if morg.rect.top > 600:
            game_state = "game_over"
            create_particles(morg.rect.centerx, morg.rect.centery, BLACK, 40)
            if death_sound:
                death_sound.play()
        
        if morg.health <= 0:
            game_state = "game_over"
            create_particles(morg.rect.centerx, morg.rect.centery, RED, 50)
            if death_sound:
                death_sound.play()
        
        # Победа
        if morg.rect.x > 4900:
            game_state = "win"
            morg.score += morg.coins * 100 + morg.health * 200
            if win_sound:
                win_sound.play()
            if egg_sound:
                egg_sound.stop()  # Останавливаем яйца при победе
    
    # Отрисовка
    if game_state == "menu":
        screen.fill(SKY_BLUE)
        for cloud in clouds:
            cloud.draw()
        
        title = big_font.render("МОРГ ПРОТИВ НАВАЛЬНОГО", True, RED)
        subtitle = font.render("5000м КАРТЫ | 30+ ВРАГОВ | 4 БУРГЕРА | 100 МОНЕТ", True, BLACK)
        screen.blit(title, (150, 200))
        screen.blit(subtitle, (100, 280))
        
        screen.blit(morg_img, (200, 350))
        screen.blit(navalniy_img, (450, 350))
        screen.blit(burger_img, (700, 350))
        
        start_text = font.render("НАЖМИ SPACE - ПИУ-ПИУ! 🎵", True, BLACK)
        screen.blit(start_text, (300, 500))
        controls = font.render("←/A →/D - ДВИГАТЬ | ↑/SPACE - ПИУ! | R - РЕСТАРТ", True, BLACK)
        screen.blit(controls, (120, 550))
        
        # Индикатор звуков
        sound_text = small_font.render(f"🔊 ПИУ: {'✅' if jump_sound else '❌'} | 🥚 ЯЙЦА: {'✅' if egg_sound else '❌'} | 👹 НАВАЛЬНЫЙ: {'✅' if navalny_sound else '❌'}", True, BLACK)
        screen.blit(sound_text, (250, 30))
    
    elif game_state == "game":
        screen.fill(SKY_BLUE)
        
        for cloud in clouds:
            cloud.draw()
        
        # Отрисовка платформ
        for platform in level_platforms:
            platform.draw(camera_x)
        
        # Отрисовка врагов
        for enemy in level_enemies:
            enemy.draw(camera_x)
        
        # Отрисовка бургеров
        for burger in level_burgers:
            burger.draw(camera_x)
        
        # Отрисовка монеток
        for coin in level_coins:
            coin.draw(camera_x)
        
        # Игрок
        morg.draw(camera_x)
        
        # Частицы
        for particle in particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.3
            particle['life'] -= 1
            
            if particle['life'] <= 0:
                particles.remove(particle)
                continue
            
            draw_x = particle['x'] - camera_x
            draw_y = particle['y']
            if 0 < draw_x < 1000:
                size = max(1, int(6 * (particle['life'] / particle['max_life'])))
                pygame.draw.circle(screen, particle['color'], (int(draw_x), int(draw_y)), size)
        
        # UI
        health_text = font.render(f"❤️ {morg.health}/{morg.max_health}", True, RED)
        coins_text = font.render(f"🪙 {morg.coins}", True, YELLOW)
        score_text = font.render(f"⭐ {morg.score}", True, BLACK)
        enemies_left = font.render(f"👥 {len([e for e in level_enemies if e.alive])}", True, DARK_RED)
        distance = font.render(f"📏 {5000 - int(morg.rect.x)}м до финиша", True, BLACK)
        
        screen.blit(health_text, (20, 20))
        screen.blit(coins_text, (20, 60))
        screen.blit(score_text, (20, 100))
        screen.blit(enemies_left, (20, 140))
        screen.blit(distance, (20, 180))
        
        # Индикатор силы бургера
        if morg.burger_power > 0:
            power_width = int((morg.burger_power / 300) * 200)
            pygame.draw.rect(screen, YELLOW, (780, 20, 200, 25))
            pygame.draw.rect(screen, ORANGE, (780, 20, power_width, 25))
            power_text = small_font.render("🍔 БУРГЕР МОЩЬ!", True, BLACK)
            screen.blit(power_text, (800, 23))
        
        # Предупреждение
        danger_near = any(
            enemy.alive and abs(enemy.rect.centerx - morg.rect.centerx) < 200
            for enemy in level_enemies
        )
        if danger_near and morg.invincible <= 0:
            warning_text = font.render("⚠️ НАВАЛЬНЫЙ БЛИЗКО! ⚠️", True, RED)
            screen.blit(warning_text, (350, 100))
        
        # Индикатор фонового звука
        if egg_sound:
            egg_indicator = small_font.render("🥚 ЯЙЦА ИГРАЮТ", True, (255, 200, 0))
            screen.blit(egg_indicator, (850, 100))
    
    elif game_state == "win":
        screen.fill(GREEN)
        win_text = big_font.render("ТЫ ПРОШЁЛ 5000м!", True, YELLOW)
        win_sub = font.render(f"УБИТО: {30 - len([e for e in level_enemies if e.alive]) + 20}/30", True, WHITE)
        stats = font.render(f"МОНЕТ: {morg.coins} | ОЧКИ: {morg.score}", True, WHITE)
        restart_text = font.render("НАЖМИ SPACE - В МЕНЮ | R - ЕЩЁ РАЗ", True, BLACK)
        
        screen.blit(win_text, (300, 200))
        screen.blit(win_sub, (350, 280))
        screen.blit(stats, (350, 350))
        screen.blit(restart_text, (250, 450))
        screen.blit(burger_img, (480, 500))
    
    elif game_state == "game_over":
        screen.fill(BLACK)
        over_text = big_font.render("ТЫ УМЕР...", True, RED)
        over_text2 = font.render("5000м ЭТО СЛОЖНО, ПОПРОБУЙ СНОВА", True, WHITE)
        stats = font.render(f"МОНЕТ: {morg.coins} | ОЧКИ: {morg.score}", True, YELLOW)
        restart_text = font.render("НАЖМИ SPACE - В МЕНЮ | R - РЕВАНШ", True, GREEN)
        
        screen.blit(over_text, (350, 200))
        screen.blit(over_text2, (200, 280))
        screen.blit(stats, (350, 350))
        screen.blit(restart_text, (250, 450))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
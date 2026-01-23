import pygame
import random
import math
import sys
import os

# ================== НАСТРОЙКИ ==================
WIDTH, HEIGHT = 900, 600
FPS = 60
MAX_WAVES = 100

PLAYER_SIZE = 30
PLAYER_BASE_SPEED = 5
PLAYER_MAX_HP = 100

BULLET_SPEED = 10
BULLET_RADIUS = 5

HIGHSCORE_FILE = "highscore.txt"

# ================== РЕКОРД ==================
if os.path.exists(HIGHSCORE_FILE):
    with open(HIGHSCORE_FILE, "r") as f:
        content = f.read().strip()
        if content.isdigit():
            HIGH_SCORE = int(content)
        else:
            HIGH_SCORE = 0
else:
    HIGH_SCORE = 0

# ================== ИНИЦИАЛИЗАЦИЯ ==================
pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Arena Survival")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
big_font = pygame.font.SysFont(None, 60)


# ================== ЗВУКИ ==================
def safe_sound(path):
    return pygame.mixer.Sound(path) if os.path.exists(path) else None


shoot_sound = safe_sound("shoot.wav")
hit_sound = safe_sound("hit.wav")

if os.path.exists("music.mp3"):
    pygame.mixer.music.load("music.mp3")
    pygame.mixer.music.play(-1)


# ================== ВСПОМОГАТЕЛЬНЫЕ ==================
def spawn_enemy_position():
    side = random.choice(["top", "bottom", "left", "right"])
    if side == "top":
        return random.randint(0, WIDTH), -60
    if side == "bottom":
        return random.randint(0, WIDTH), HEIGHT + 60
    if side == "left":
        return -60, random.randint(0, HEIGHT)
    return WIDTH + 60, random.randint(0, HEIGHT)


def draw_minimap(player, enemies):
    map_w, map_h = 150, 100
    map_x, map_y = WIDTH - map_w - 10, 10
    pygame.draw.rect(screen, (40, 40, 40), (map_x, map_y, map_w, map_h))
    pygame.draw.rect(screen, (200, 200, 200), (map_x, map_y, map_w, map_h), 2)

    px = map_x + (player.x / WIDTH) * map_w
    py = map_y + (player.y / HEIGHT) * map_h
    pygame.draw.circle(screen, (0, 255, 0), (int(px), int(py)), 4)

    for e in enemies:
        ex = map_x + (e.x / WIDTH) * map_w
        ey = map_y + (e.y / HEIGHT) * map_h
        pygame.draw.circle(screen, (255, 0, 0), (int(ex), int(ey)), 3)


# ================== ЧАСТИЦЫ ==================
class Particle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.dx = random.uniform(-2, 2)
        self.dy = random.uniform(-2, 2)
        self.life = 30

    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.life -= 1

    def draw(self):
        pygame.draw.circle(screen, (255, 200, 50),
                           (int(self.x), int(self.y)), 2)


# ================== КЛАССЫ ==================
class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.speed = PLAYER_BASE_SPEED
        self.max_hp = PLAYER_MAX_HP
        self.hp = self.max_hp
        self.dash_cd = 0

    def move(self, keys):
        if keys[pygame.K_w]: self.y -= self.speed
        if keys[pygame.K_s]: self.y += self.speed
        if keys[pygame.K_a]: self.x -= self.speed
        if keys[pygame.K_d]: self.x += self.speed

        self.x = max(0, min(WIDTH - PLAYER_SIZE, self.x))
        self.y = max(0, min(HEIGHT - PLAYER_SIZE, self.y))

    def dash(self):
        if self.dash_cd <= 0:
            self.speed *= 3
            self.dash_cd = 15

    def update(self):
        if self.dash_cd > 0:
            self.dash_cd -= 1
            if self.dash_cd == 0:
                self.speed = PLAYER_BASE_SPEED

    def draw(self):
        pygame.draw.rect(screen, (50, 200, 50),
                         (self.x, self.y, PLAYER_SIZE, PLAYER_SIZE))


class Bullet:
    def __init__(self, x, y, angle, damage):
        self.x = x
        self.y = y
        self.dx = math.cos(angle) * BULLET_SPEED
        self.dy = math.sin(angle) * BULLET_SPEED
        self.damage = damage

    def update(self):
        self.x += self.dx
        self.y += self.dy

    def draw(self):
        pygame.draw.circle(screen, (255, 220, 0),
                           (int(self.x), int(self.y)), BULLET_RADIUS)

    def offscreen(self):
        return self.x < 0 or self.x > WIDTH or self.y < 0 or self.y > HEIGHT


class Enemy:
    def __init__(self, wave, boss=False):
        self.x, self.y = spawn_enemy_position()
        self.last_hit = 0
        self.hit_delay = 600

        if boss:
            self.type = "boss"
            self.size = 60
            self.max_hp = 600 + wave * 50
            self.speed = 1.4
            self.damage = 12
        else:
            self.type = random.choice(["normal", "fast", "tank"])
            if self.type == "normal":
                self.size = 25
                self.max_hp = 50 + wave * 5
                self.speed = 2.2
                self.damage = 5
            elif self.type == "fast":
                self.size = 20
                self.max_hp = 35 + wave * 3
                self.speed = 3.5
                self.damage = 3
            else:
                self.size = 35
                self.max_hp = 90 + wave * 8
                self.speed = 1.6
                self.damage = 8

        self.hp = self.max_hp

    def update(self, player):
        angle = math.atan2(
            player.y + PLAYER_SIZE // 2 - self.y,
            player.x + PLAYER_SIZE // 2 - self.x
        )
        self.x += math.cos(angle) * self.speed
        self.y += math.sin(angle) * self.speed

    def draw(self):
        color = (200, 50, 50)
        if self.type == "fast": color = (255, 140, 50)
        if self.type == "tank": color = (140, 50, 50)
        if self.type == "boss": color = (160, 0, 200)

        pygame.draw.circle(screen, color,
                           (int(self.x), int(self.y)), self.size)

        ratio = self.hp / self.max_hp
        pygame.draw.rect(screen, (80, 0, 0),
                         (self.x - 25, self.y - self.size - 10, 50, 6))
        pygame.draw.rect(screen, (0, 220, 0),
                         (self.x - 25, self.y - self.size - 10,
                          50 * ratio, 6))


# ================== МЕНЮ АПГРЕЙДОВ ==================
EVENTS = [
    "DOUBLE_DAMAGE",
    "FAST_ENEMIES",
    "SLOW_MOTION",
    "HEAL_PLAYER"
]


def upgrade_menu():
    while True:
        screen.fill((20, 20, 20))
        screen.blit(big_font.render("UPGRADE", True, (255, 255, 255)),
                    (WIDTH // 2 - 120, 120))

        screen.blit(font.render("1 - Bullet Damage +5", True, (200, 200, 200)), (300, 260))
        screen.blit(font.render("2 - Player Speed +1", True, (200, 200, 200)), (300, 310))
        screen.blit(font.render("3 - Max HP +20", True, (200, 200, 200)), (300, 360))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                return event.key


def show_instructions():
    while True:
        screen.fill((15, 15, 20))

        title = big_font.render("ARENA SURVIVAL", True, (255, 255, 255))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))

        lines = [
            "CONTROLS:",
            "W A S D   - Move",
            "LMB       - Shoot",
            "SPACE     - Dash",
            "LEFT SHIFT - Slow Time",
            "P         - Pause",
            "",
            "GAMEPLAY:",
            "• Survive enemy waves",
            "• Each wave is harder than the previous one",
            "• Boss appears every 10 waves",
            "",
            "UPGRADES:",
            "• Choose one upgrade after each wave",
            "",
            "ENTER  - Start Game",
            "ESC    - Exit"
        ]

        y = 140
        for line in lines:
            text = font.render(line, True, (200, 200, 200))
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, y))
            y += 30

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


# ================== ИГРА ==================
def main():
    global HIGH_SCORE

    player = Player()
    bullets = []
    enemies = []
    particles = []
    time_scale = 1.0
    time_slow_timer = 0
    screen_shake = 0

    wave = 1
    score = 0
    bullet_damage = 20

    enemies_to_spawn = 5
    game_over = False
    paused = False

    event_active = None
    event_timer = 0
    event_text = ""

    time_scale = 1.0
    time_slow_timer = 0

    while True:
        clock.tick(FPS)
        screen.fill((25, 25, 25))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if game_over and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return  # ← ВАЖНО
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LSHIFT and time_slow_timer <= 0:
                    time_scale = 0.3
                    time_slow_timer = FPS * 2

                if event.key == pygame.K_p:
                    paused = not paused
                if event.key == pygame.K_SPACE:
                    player.dash()
                    if event.key == pygame.K_LSHIFT and time_slow_timer <= 0:
                        time_scale = 0.35
                        time_slow_timer = FPS * 2
                        screen_shake = 12

            if not paused and not game_over and event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                angle = math.atan2(my - player.y, mx - player.x)
                bullets.append(Bullet(
                    player.x + PLAYER_SIZE // 2,
                    player.y + PLAYER_SIZE // 2,
                    angle, bullet_damage))
                if shoot_sound: shoot_sound.play()

        if not paused and not game_over:
            # ===== UPDATE PARTICLES =====
            for p in particles[:]:
                p.update()
                if p.life <= 0:
                    particles.remove(p)
            # RESET TIME SCALE EACH FRAME
            time_scale = 1.0

            if event_active == "SLOW_MOTION":
                time_scale = 0.4

            if event_active == "SLOW_MOTION":
                time_scale = 0.4

            if event_timer > 0:
                event_timer -= 1
            else:
                if event_active == "DOUBLE_DAMAGE":
                    bullet_damage //= 2
                event_active = None


            keys = pygame.key.get_pressed()
            player.move(keys)
            player.update()

            if enemies_to_spawn > 0:
                if wave % 10 == 0 and enemies_to_spawn == 1:
                    enemies.append(Enemy(wave, boss=True))
                else:
                    enemies.append(Enemy(wave))
                enemies_to_spawn -= 1

            if not enemies and enemies_to_spawn == 0:
                wave += 1
                if wave > MAX_WAVES:
                    game_over = True
                else:
                    key = upgrade_menu()
                    if key == pygame.K_1:
                        bullet_damage += 5
                    elif key == pygame.K_2:
                        player.speed += 1
                    elif key == pygame.K_3:
                        player.max_hp += 20
                        player.hp += 20
                    enemies_to_spawn = 5 + wave * 2
                    # START RANDOM EVENT (during wave)
                    if random.random() < 0.6:
                        event_active = random.choice(EVENTS)
                        event_timer = FPS * 8

                        if event_active == "DOUBLE_DAMAGE":
                            event_text = "EVENT: DOUBLE DAMAGE!"
                            bullet_damage *= 2

                        elif event_active == "FAST_ENEMIES":
                            event_text = "EVENT: ENEMIES ENRAGED!"

                        elif event_active == "SLOW_MOTION":
                            event_text = "EVENT: SLOW MOTION!"

                        elif event_active == "HEAL_PLAYER":
                            event_text = "EVENT: HEAL!"
                            player.hp = min(player.max_hp, player.hp + 30)

            for bullet in bullets[:]:
                bullet.x += bullet.dx * time_scale
                bullet.y += bullet.dy * time_scale
                if bullet.offscreen():
                    bullets.remove(bullet)

            # ===== ENEMY UPDATE + DAMAGE + BULLET HIT =====
            for enemy in enemies[:]:
                angle = math.atan2(
                    player.y + PLAYER_SIZE // 2 - enemy.y,
                    player.x + PLAYER_SIZE // 2 - enemy.x
                )

                speed = enemy.speed
                if event_active == "FAST_ENEMIES":
                    speed *= 1.7

                enemy.x += math.cos(angle) * speed * time_scale
                enemy.y += math.sin(angle) * speed * time_scale

                # DAMAGE PLAYER
                if math.hypot(enemy.x - player.x, enemy.y - player.y) < enemy.size:
                    now = pygame.time.get_ticks()
                    if now - enemy.last_hit >= enemy.hit_delay:
                        player.hp -= enemy.damage
                        enemy.last_hit = now
                        if player.hp <= 0:
                            game_over = True

                # BULLET HIT
                for bullet in bullets[:]:
                    if math.hypot(enemy.x - bullet.x, enemy.y - bullet.y) < enemy.size:
                        enemy.hp -= bullet.damage
                        bullets.remove(bullet)
                        if enemy.hp <= 0:
                            enemies.remove(enemy)
                            score += 10
                            if hit_sound:
                                hit_sound.play()
                            for _ in range(8):
                                particles.append(Particle(enemy.x, enemy.y))
                        break
            # ===== RENDER =====
            player.draw()
            for bullet in bullets:
                bullet.draw()
            for enemy in enemies:
                enemy.draw()
            for p in particles:
                p.draw()

            draw_minimap(player, enemies)

            screen.blit(font.render(f"HP: {player.hp}", True, (255, 255, 255)), (10, 10))
            screen.blit(font.render(f"Wave: {wave}", True, (255, 255, 255)), (10, 40))
            screen.blit(font.render(f"Bullet DMG: {bullet_damage}", True, (255, 255, 0)), (10, 70))
            screen.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (10, 100))

            if paused:
                screen.blit(big_font.render("PAUSED", True, (255, 255, 255)),
                            (WIDTH // 2 - 120, HEIGHT // 2 - 40))

            if game_over:
                HIGH_SCORE = max(HIGH_SCORE, score)
                with open(HIGHSCORE_FILE, "w") as f:
                    f.write(str(HIGH_SCORE))
                screen.blit(big_font.render("GAME OVER", True, (255, 50, 50)),
                            (WIDTH // 2 - 150, HEIGHT // 2 - 40))

            if event_timer > 0:
                txt = big_font.render(event_text, True, (255, 200, 50))
                screen.blit(
                    txt,
                    (WIDTH // 2 - txt.get_width() // 2, 100)
                )

            pygame.display.flip()


if __name__ == "__main__":
    while True:
        show_instructions()
        main()

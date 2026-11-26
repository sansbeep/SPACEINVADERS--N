import random
import pygame

W, H = 600, 700
pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Invaders")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

ASSETS = r"C:\Users\Viraj\OneDrive\Desktop\Codingal\pygamemastery\spaceinvadersassets"
load = lambda n: pygame.image.load(f"{ASSETS}\\{n}.png").convert_alpha()
player_img, enemy_img = load("player"), load("green")
bullet_img = pygame.transform.scale(load("bullet"), (6, 14))

def new_wave(speed):
    return [pygame.Rect(60 + c * 50, 70 + r * 60, 40, 40) for r in range(3) for c in range(10)], speed

def reset():
    # every variable assigned here must be listed as global,
    # otherwise it only exists inside reset()
    global player, bullets, enemy_bullets, enemies, speed, direction, score, lives, state
    player = pygame.Rect(W // 2 - 30, H - 60, 60, 30)
    bullets, enemy_bullets = [], []
    enemies, speed = new_wave(1.0)
    direction, score, lives, state = 1, 0, 3, "playing"

reset()
cooldown = 0

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            raise SystemExit
        if e.type == pygame.KEYDOWN and e.key == pygame.K_r and state != "playing":
            reset()

    keys = pygame.key.get_pressed()
    if state == "playing":
        # right minus left (True/False count as 1/0)
        move = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        player.x += move * 6
        player.clamp_ip(screen.get_rect())
        cooldown -= 1
        if keys[pygame.K_SPACE] and cooldown <= 0:
            bullets.append(pygame.Rect(player.centerx - 3, player.top - 14, 6, 14))  # a Rect, not a tuple
            cooldown = 20

        for en in enemies:
            en.x += direction * speed
        if enemies and (min(e.left for e in enemies) < 10 or max(e.right for e in enemies) > W - 10):
            direction *= -1
            for en in enemies:
                en.y += 20
        if enemies and random.random() < 0.03:
            s = random.choice(enemies)
            enemy_bullets.append(pygame.Rect(s.centerx - 3, s.bottom, 6, 14))

        bullets = [b.move(0, -10) for b in bullets if b.bottom > 0]
        enemy_bullets = [b.move(0, 5) for b in enemy_bullets if b.top < H]
        for b in bullets[:]:  # loop over a copy so removing is safe
            hit = next((en for en in enemies if en.colliderect(b)), None)
            if hit:
                enemies.remove(hit)
                bullets.remove(b)
                score += 10
        for b in enemy_bullets[:]:
            if b.colliderect(player):
                enemy_bullets.remove(b)
                lives -= 1

        if not enemies:
            enemies, speed = new_wave(speed + 0.5)
            bullets, enemy_bullets = [], []
        if lives <= 0 or any(en.bottom > player.top for en in enemies):
            state = "over"

    screen.fill((10, 10, 20))
    screen.blit(player_img, player)
    for en in enemies:
        screen.blit(enemy_img, en)
    for b in bullets + enemy_bullets:
        screen.blit(bullet_img, b)
    screen.blit(font.render(f"Score {score}", True, (255, 255, 255)), (10, 10))
    screen.blit(font.render(f"Lives {lives}", True, (255, 255, 255)), (W - 110, 10))
    if state == "over":
        msg = font.render("GAME OVER - press R", True, (255, 255, 255))
        screen.blit(msg, msg.get_rect(center=(W // 2, H // 2)))
    pygame.display.flip()
    clock.tick(60)
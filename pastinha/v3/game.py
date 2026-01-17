import pygame
import random
import math


pygame.init()


WIDTH, HEIGHT = 1200, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Star Wars - Hiperespaço")
clock = pygame.time.Clock()


NUM_STARS = 900
stars = []
for _ in range(NUM_STARS):
    x = random.randint(0, WIDTH)
    y = random.randint(0, HEIGHT)
    z = random.randint(1, WIDTH)
    stars.append([x, y, z])

player_img = pygame.image.load("player.png")
enemy_img = pygame.image.load("enemy.png")

player_img = pygame.transform.scale(player_img, (50, 50))
enemy_img = pygame.transform.scale(enemy_img, (40, 40))

player_rect = player_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))
player_speed = 5

enemies = []

def spawn_enemy():
    x, y = random.choice([(random.randint(0, WIDTH), random.choice([0, HEIGHT])),
                           (random.choice([0, WIDTH]), random.randint(0, HEIGHT))])
    enemies.append(pygame.Rect(x, y, 40, 40))


class FireOrb:
    def __init__(self, x, y, angle):
        self.x = x
        self.y = y
        self.speed = 6
        self.radius = 10
        self.color = (255, 0, 0)
        self.angle = angle
        self.dx = math.cos(math.radians(angle)) * self.speed
        self.dy = math.sin(math.radians(angle)) * self.speed

    def move(self):
        self.x += self.dx
        self.y += self.dy

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

class MagicWave:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 10
        self.max_radius = 150
        self.growth_speed = 6
        self.active = True

    def expand(self):
        if self.radius < self.max_radius:
            self.radius += self.growth_speed
        else:
            self.active = False

    def draw(self):
        pygame.draw.circle(screen, (160, 32, 240), (self.x, self.y), self.radius, 2)

fire_orbs = []
magic_waves = []
attack_cooldown = 0
attack_delay = 10

def launch_attack():
    global attack_cooldown
    if attack_cooldown == 0:
        angles = [0, 45, 90, 135, 180, 225, 270, 315]
        for angle in angles:
            fire_orbs.append(FireOrb(player_rect.centerx, player_rect.centery, angle))
        magic_waves.append(MagicWave(player_rect.centerx, player_rect.centery))
        attack_cooldown = attack_delay
        

def main():
    global attack_cooldown
    running = True
    while running:
        screen.fill((0, 0, 0)) 
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        
        for star in stars:
            star[2] -= 5
            if star[2] <= 0:
                star[0] = random.randint(0, WIDTH)
                star[1] = random.randint(0, HEIGHT)
                star[2] = WIDTH
            sx = int((star[0] - WIDTH // 2) * (WIDTH / star[2]) + WIDTH // 2)
            sy = int((star[1] - HEIGHT // 2) * (WIDTH / star[2]) + HEIGHT // 2)
            size = max(1, int(5 * (1 - star[2] / WIDTH)))
            pygame.draw.circle(screen, (255, 255, 255), (sx, sy), size)
        
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_rect.left > 0:
            player_rect.x -= player_speed
        if keys[pygame.K_RIGHT] and player_rect.right < WIDTH:
            player_rect.x += player_speed
        if keys[pygame.K_UP] and player_rect.top > 0:
            player_rect.y -= player_speed
        if keys[pygame.K_DOWN] and player_rect.bottom < HEIGHT:
            player_rect.y += player_speed

        
        if random.randint(1, 100) == 1:
            spawn_enemy()

       
        launch_attack()
        if attack_cooldown > 0:
            attack_cooldown -= 1

        
        orbs_to_remove = []
        enemies_to_remove = []
        waves_to_remove = []

       
        for orb in fire_orbs:
            orb.move()
            orb.draw()
            if not (0 <= orb.x <= WIDTH and 0 <= orb.y <= HEIGHT):
                orbs_to_remove.append(orb)
            else:
                for enemy in enemies:
                    if enemy.collidepoint(orb.x, orb.y):
                        enemies_to_remove.append(enemy)
                        orbs_to_remove.append(orb)
                        break

        
        for wave in magic_waves:
            wave.expand()
            wave.draw()
            for enemy in enemies:
                if math.hypot(enemy.centerx - wave.x, enemy.centery - wave.y) < wave.radius:
                    enemies_to_remove.append(enemy)
            if not wave.active:
                waves_to_remove.append(wave)

       
        for orb in orbs_to_remove:
            if orb in fire_orbs:  
                fire_orbs.remove(orb)
        for enemy in enemies_to_remove:
            if enemy in enemies: 
                enemies.remove(enemy)
        for wave in waves_to_remove:
            if wave in magic_waves:  
                magic_waves.remove(wave)

        for enemy in enemies:
            screen.blit(enemy_img, enemy)

        screen.blit(player_img, player_rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    pygame.init()
    main()
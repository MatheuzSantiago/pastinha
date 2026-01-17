import pygame
import random


pygame.init()


WIDTH, HEIGHT = 1200, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Star Wars - Hiperespaço")
clock = pygame.time.Clock()


NUM_STARS = 900
stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, WIDTH)] for _ in range(NUM_STARS)]


def load_and_resize(image_path, size):
    return pygame.transform.scale(pygame.image.load(image_path), size)

player_right_img = load_and_resize("player.png", (50, 50))
player_left_img = load_and_resize("player_left.png", (50, 50))
enemy_img = load_and_resize("enemy.png", (40, 40))


player_img = player_right_img  
player_rect = player_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))
player_speed = 5
player_direction = 1


enemies = []

def spawn_enemy():
    x, y = random.choice([(random.randint(0, WIDTH), random.choice([0, HEIGHT])),
                           (random.choice([0, WIDTH]), random.randint(0, HEIGHT))])
    enemies.append(pygame.Rect(x, y, 40, 40))


class HeatVision:
    def __init__(self, x, y, direction):
        self.x = x + (30 * direction) 
        self.y = y
        self.length = 0
        self.max_length = 300
        self.growth_rate = 15
        self.width = 4
        self.lifetime = 20
        self.direction = direction
        self.active = True

    def expand(self):
        if self.length < self.max_length:
            self.length += self.growth_rate
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.active = False

    def strike(self):
        for enemy in enemies[:]:
            hitbox = pygame.Rect(self.x, self.y - self.width // 2, self.length * self.direction, self.width)
            if enemy.colliderect(hitbox):
                enemies.remove(enemy)

    def draw(self):
        pygame.draw.line(screen, (255, 0, 0), 
                         (self.x, self.y), 
                         (self.x + self.length * self.direction, self.y), 
                         int(self.width))

heat_visions = []
attack_cooldown = 0
attack_delay = 60

def launch_heat_vision():
    global attack_cooldown
    if attack_cooldown == 0:
        heat_visions.append(HeatVision(player_rect.centerx, player_rect.centery, player_direction))
        attack_cooldown = attack_delay


def main():
    global attack_cooldown, player_direction, player_img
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
            player_direction = -1
            player_img = player_left_img
        if keys[pygame.K_RIGHT] and player_rect.right < WIDTH:
            player_rect.x += player_speed
            player_direction = 1
            player_img = player_right_img
        if keys[pygame.K_UP] and player_rect.top > 0:
            player_rect.y -= player_speed
        if keys[pygame.K_DOWN] and player_rect.bottom < HEIGHT:
            player_rect.y += player_speed

        for enemy in enemies:
            if enemy.x < player_rect.x:
                enemy.x += 2
            if enemy.x > player_rect.x:
                enemy.x -= 2
            if enemy.y < player_rect.y:
                enemy.y += 2
            if enemy.y > player_rect.y:
                enemy.y -= 2

        if random.randint(1, 100) == 1:
            spawn_enemy()

        launch_heat_vision()
        if attack_cooldown > 0:
            attack_cooldown -= 1

        for vision in heat_visions[:]:
            vision.expand()
            vision.strike()
            vision.draw()
            if not vision.active or vision.x > WIDTH or vision.x < 0:
                heat_visions.remove(vision)

        for enemy in enemies:
            screen.blit(enemy_img, enemy)

        screen.blit(player_img, player_rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    pygame.init()
    main()
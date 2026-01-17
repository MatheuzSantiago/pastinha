import pygame
import random
import os


pygame.init()


WIDTH, HEIGHT = 1200, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Star Wars - Hiperespaço")
clock = pygame.time.Clock()


MAP_WIDTH, MAP_HEIGHT = 3000, 2000


NUM_STARS = 900
stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, WIDTH)] for _ in range(NUM_STARS)]


def load_and_resize(image_path, size):
    return pygame.transform.scale(pygame.image.load(image_path), size)

player_right_img = load_and_resize("player.png", (50, 50))
player_left_img = load_and_resize("player_left.png", (50, 50))
enemy_img = load_and_resize("enemy.png", (40, 40))


player_img = player_right_img
player_speed = 5
player_direction = 1
player_rect = player_img.get_rect(center=(MAP_WIDTH // 2, MAP_HEIGHT // 2))
player_health = 100 


player_xp = 0
xp_to_level_up = 100
player_level = 1

camera_x, camera_y = 0, 0

trails = []
heat_visions = []
heat_vision_cooldown = 0  


def draw_starwars_background():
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


class HeatVision:
    def __init__(self, x, y, direction):
        self.x = x + (30 * direction)
        self.y = y
        self.length = 0
        self.max_length = 400
        self.growth_rate = 20
        self.width = 6
        self.lifetime = 20 
        self.direction = direction
        self.active = True

    def expand(self):
        """Aumenta o tamanho do feixe e diminui sua vida útil."""
        if self.length < self.max_length:
            self.length += self.growth_rate
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.active = False

    def strike(self):
        """Verifica colisão do feixe com inimigos."""
        global score, player_xp
        hitbox = pygame.Rect(self.x, self.y - self.width // 2, self.length * self.direction, self.width)
        for e in enemy[:]:
            if e.rect.colliderect(hitbox):
                enemy.remove(e)
                score += 10
                player_xp += 20  

    def draw(self):
        """Desenha o feixe vermelho."""
        pygame.draw.line(screen, (255, 0, 0),
                         (self.x - camera_x, self.y - camera_y),
                         (self.x + self.length * self.direction - camera_x, self.y - camera_y),
                         self.width)


class Trail:
    def __init__(self, x, y, color, lifetime):
        self.rect = pygame.Rect(x - 10, y - 10, 20, 20)
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime

    def update(self):
        """Atualiza a trilha e verifica colisão com inimigos."""
        global score, player_xp
        self.lifetime -= 1

       
        for e in enemy[:]:
            if self.rect.colliderect(e.rect):
                enemy.remove(e)
                score += 5
                player_xp += 20 

        return self.lifetime > 0

    def draw(self):
        """Desenha a trilha com efeito de desvanecimento."""
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        surface = pygame.Surface((20, 20), pygame.SRCALPHA)
        surface.fill((*self.color, alpha))
        screen.blit(surface, (self.rect.x - camera_x, self.rect.y - camera_y))

class Enemy:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 40, 40)
        self.speed = 3
        self.vel_x = 0
        self.vel_y = 0

    def update(self):
        target_x = player_rect.centerx
        target_y = player_rect.centery

        dx = target_x - self.rect.centerx
        dy = target_y - self.rect.centery
        dist = (dx ** 2 + dy ** 2) ** 0.5

        if dist != 0:
            dx /= dist
            dy /= dist

        self.vel_x += dx * 0.5
        self.vel_y += dy * 0.5

        max_speed = self.speed
        speed = (self.vel_x ** 2 + self.vel_y ** 2) ** 0.5
        if speed > max_speed:
            self.vel_x = (self.vel_x / speed) * max_speed
            self.vel_y = (self.vel_y / speed) * max_speed

        self.rect.x += self.vel_x
        self.rect.y += self.vel_y

    def draw(self):
        screen.blit(enemy_img, (self.rect.x - camera_x, self.rect.y - camera_y))


score = 0
high_score = 0
high_score_file = "high_score.txt"

def load_high_score():
    global high_score
    if os.path.exists(high_score_file):
        with open(high_score_file, 'r') as file:
            high_score = int(file.read())
    else:
        high_score = 0

def save_high_score():
    with open(high_score_file, 'w') as file:
        file.write(str(high_score))

def draw_score():
    font = pygame.font.SysFont("Arial", 30)
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    high_score_text = font.render(f"High Score: {high_score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    screen.blit(high_score_text, (WIDTH - high_score_text.get_width() - 10, 10))

def draw_health_bar():
    bar_width = 200
    bar_height = 20
    x, y = 10, HEIGHT - bar_height - 40  
    health_ratio = player_health / 100

    pygame.draw.rect(screen, (255, 0, 0), (x, y, bar_width, bar_height))
    pygame.draw.rect(screen, (255, 255, 255), (x, y, bar_width, bar_height), 2)


def draw_xp_bar():
    global player_xp, xp_to_level_up, player_level

   
    if player_xp >= xp_to_level_up:
        player_xp -= xp_to_level_up
        player_level += 1

    
    bar_width = 200
    bar_height = 25  
    x, y = 10, HEIGHT - bar_height - 10  
    xp_ratio = player_xp / xp_to_level_up

    pygame.draw.rect(screen, (50, 50, 50), (x, y, bar_width, bar_height))  
    pygame.draw.rect(screen, (0, 0, 255), (x, y, bar_width * xp_ratio, bar_height))  
    pygame.draw.rect(screen, (255, 255, 255), (x, y, bar_width, bar_height), 2)  


    font = pygame.font.SysFont("Arial", 20)
    level_text = font.render(f"Level: {player_level}", True, (255, 255, 255))
    screen.blit(level_text, (x + bar_width + 10, y + 2))


enemy = []

def handle_enemies():
    """Atualiza e desenha inimigos."""
    for e in enemy:
        e.update()
        e.draw()

    if random.randint(1, 60) == 1:
        spawn_enemy()

def spawn_enemy():
    x = random.randint(0, MAP_WIDTH)
    y = random.randint(0, MAP_HEIGHT)
    enemy.append(Enemy(x, y))




def handle_movement(keys):
    global player_img, player_direction, camera_x, camera_y

    moved = False

    if keys[pygame.K_LEFT] and player_rect.left > 0:
        player_rect.x -= player_speed
        player_direction = -1
        player_img = player_left_img
        moved = True
    if keys[pygame.K_RIGHT] and player_rect.right < MAP_WIDTH:
        player_rect.x += player_speed
        player_direction = 1
        player_img = player_right_img
        moved = True
    if keys[pygame.K_UP] and player_rect.top > 0:
        player_rect.y -= player_speed
        moved = True
    if keys[pygame.K_DOWN] and player_rect.bottom < MAP_HEIGHT:
        player_rect.y += player_speed
        moved = True

    camera_x = player_rect.centerx - WIDTH // 2
    camera_y = player_rect.centery - HEIGHT // 2

    
    if moved:
        trails.append(Trail(player_rect.centerx, player_rect.centery, (0, 255, 255), 40))


def main():
    global player_health, score, player_xp, player_level, heat_vision_cooldown, heat_visions

    load_high_score()
    player_health = 100
    score = 0
    player_xp = 0
    player_level = 1
    heat_visions = []
    heat_vision_cooldown = 0

    running = True
    while running:
        screen.fill((0, 0, 0))
        draw_starwars_background()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_high_score()
                running = False

            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and heat_vision_cooldown == 0:
                    heat_visions.append(HeatVision(player_rect.centerx, player_rect.centery, player_direction))
                    heat_vision_cooldown = 40   

        keys = pygame.key.get_pressed()
        handle_movement(keys)

        handle_enemies()

        
        for trail in trails[:]:
            if trail.update():
                trail.draw()
            else:
                trails.remove(trail)

        
        for vision in heat_visions[:]:
            vision.expand()
            vision.strike()
            vision.draw()
            if not vision.active:
                heat_visions.remove(vision)

        
        if heat_vision_cooldown > 0:
            heat_vision_cooldown -= 1

        screen.blit(player_img, (player_rect.x - camera_x, player_rect.y - camera_y))

        draw_score()
        draw_health_bar()
        draw_xp_bar()

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()

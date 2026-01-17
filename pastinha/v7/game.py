import pygame
import random
import os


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
flash_right_img = load_and_resize("flash.png", (50, 50))
flash_left_img = load_and_resize("flash_left.png", (50, 50))
enemy_img = load_and_resize("enemy.png", (40, 40))


player_img = player_right_img
player_speed = 5
player_direction = 1
player_rect = player_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))


flash_speed = 15
flash_img = flash_right_img


enemies = []

def spawn_enemy():
    """Cria inimigos em posições aleatórias nas bordas da tela."""
    x, y = random.choice([
        (random.randint(0, WIDTH), random.choice([0, HEIGHT])),
        (random.choice([0, WIDTH]), random.randint(0, HEIGHT))
    ])
    enemies.append(pygame.Rect(x, y, 40, 40))



class Trail:
    def __init__(self, x, y, color, lifetime):
        self.x = x
        self.y = y
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime

    def update(self):
        """Atualiza a vida da trilha (desaparece com o tempo)."""
        self.lifetime -= 1
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        return alpha > 0

    def draw(self):
        """Desenha a trilha com efeito de fade."""
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        surface = pygame.Surface((20, 20), pygame.SRCALPHA)
        surface.fill((*self.color, alpha))
        screen.blit(surface, (self.x, self.y))


flash_trails = []
player_trails = []



class Tornado:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 10
        self.max_radius = 200
        self.growth_speed = 15
        self.lifetime = 30
        self.active = True

    def expand(self):
        """Expande o tornado, suga inimigos e causa dano."""
        global score
        if self.radius < self.max_radius:
            self.radius += self.growth_speed
        self.lifetime -= 1

        
        for enemy in enemies[:]:
            distance = ((enemy.centerx - self.x)**2 + (enemy.centery - self.y)**2)**0.5
            if distance < self.radius:
                enemies.remove(enemy)
                score += 15

        if self.lifetime <= 0:
            self.active = False

    def draw(self):
        """Desenha o tornado com um efeito circular."""
        pygame.draw.circle(screen, (135, 206, 250), (self.x, self.y), int(self.radius), 2)


tornadoes = []
tornado_cooldown = 0
tornado_delay = 120  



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
        """Aumenta o tamanho do feixe."""
        if self.length < self.max_length:
            self.length += self.growth_rate
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.active = False

    def strike(self):
        """Verifica colisões com inimigos."""
        global score
        for enemy in enemies[:]:
            hitbox = pygame.Rect(self.x, self.y - self.width // 2, self.length * self.direction, self.width)
            if enemy.colliderect(hitbox):
                enemies.remove(enemy)
                score += 10

    def draw(self):
        """Desenha a linha vermelha do laser."""
        pygame.draw.line(screen, (255, 0, 0),
                         (self.x, self.y),
                         (self.x + self.length * self.direction, self.y),
                         int(self.width))

heat_visions = []
heat_vision_cooldown = 0
heat_vision_delay = 60



score = 0
high_score = 0
high_score_file = "high_score.txt"

def load_high_score():
    """Carrega a maior pontuação salva em arquivo."""
    global high_score
    if os.path.exists(high_score_file):
        with open(high_score_file, 'r') as file:
            high_score = int(file.read())
    else:
        high_score = 0

def save_high_score():
    """Salva a maior pontuação no arquivo."""
    global high_score
    with open(high_score_file, 'w') as file:
        file.write(str(high_score))

def draw_score():
    """Desenha a pontuação atual e a maior pontuação na tela."""
    font = pygame.font.SysFont("Arial", 30)
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    high_score_text = font.render(f"High Score: {high_score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    screen.blit(high_score_text, (WIDTH - high_score_text.get_width() - 10, 10))



def show_menu():
    """Exibe o menu de seleção de personagem."""
    font = pygame.font.SysFont("Arial", 50)
    screen.fill((0, 0, 0))

    title = font.render("Escolha um Player", True, (255, 255, 255))
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 3 - 50))

    option1 = font.render("1. Jogador Normal (Visão de Calor + Trilha Azul)", True, (255, 255, 255))
    option2 = font.render("2. Flash (Tornado + Trilha Vermelha)", True, (255, 255, 255))

    screen.blit(option1, (WIDTH // 2 - option1.get_width() // 2, HEIGHT // 2))
    screen.blit(option2, (WIDTH // 2 - option2.get_width() // 2, HEIGHT // 2 + 50))

    pygame.display.flip()


    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return "normal"
                if event.key == pygame.K_2:
                    return "flash"



def handle_movement(keys):
    """Gerencia a movimentação do jogador e cria trilhas."""
    global player_img, player_direction

    if keys[pygame.K_LEFT] and player_rect.left > 0:
        player_rect.x -= player_speed
        player_direction = -1
        player_img = player_left_img if player_choice == "normal" else flash_left_img
    if keys[pygame.K_RIGHT] and player_rect.right < WIDTH:
        player_rect.x += player_speed
        player_direction = 1
        player_img = player_right_img if player_choice == "normal" else flash_right_img
    if keys[pygame.K_UP] and player_rect.top > 0:
        player_rect.y -= player_speed
    if keys[pygame.K_DOWN] and player_rect.bottom < HEIGHT:
        player_rect.y += player_speed

    
    if player_choice == "flash":
        flash_trails.append(Trail(player_rect.centerx, player_rect.centery, (255, 0, 0), 15))
    else:
        player_trails.append(Trail(player_rect.centerx, player_rect.centery, (0, 0, 255), 15))


def handle_enemies():
    """Gerencia a movimentação e spawn dos inimigos."""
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


def update_high_score():
    """Atualiza a maior pontuação."""
    global high_score
    if score > high_score:
        high_score = score


def draw_background():
    """Desenha o fundo de estrelas em movimento."""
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



def main():
    """Loop principal do jogo."""
    global score, heat_vision_cooldown, tornado_cooldown, player_img, player_rect, player_speed
    global player_choice

    load_high_score()

    player_choice = show_menu()

    if player_choice == "flash":
        player_img = flash_right_img
        player_speed = flash_speed

    running = True
    while running:
        screen.fill((0, 0, 0))
        draw_background()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_high_score()
                running = False

            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    
                    if player_choice == "flash" and tornado_cooldown == 0:
                        tornadoes.append(Tornado(player_rect.centerx, player_rect.centery))
                        tornado_cooldown = tornado_delay

                    
                    if player_choice == "normal" and heat_vision_cooldown == 0:
                        heat_visions.append(HeatVision(player_rect.centerx, player_rect.centery, player_direction))
                        heat_vision_cooldown = heat_vision_delay

        keys = pygame.key.get_pressed()
        handle_movement(keys)

        handle_enemies()

        
        if tornado_cooldown > 0:
            tornado_cooldown -= 1
        if heat_vision_cooldown > 0:
            heat_vision_cooldown -= 1

       
        for tornado in tornadoes[:]:
            tornado.expand()
            tornado.draw()
            if not tornado.active:
                tornadoes.remove(tornado)

        for vision in heat_visions[:]:
            vision.expand()
            vision.strike()
            vision.draw()
            if not vision.active:
                heat_visions.remove(vision)

        
        for trail in flash_trails[:]:
            if not trail.update():
                flash_trails.remove(trail)
            else:
                trail.draw()

        
        for trail in player_trails[:]:
            if not trail.update():
                player_trails.remove(trail)
            else:
                trail.draw()

       
        for enemy in enemies:
            screen.blit(enemy_img, enemy)

       
        screen.blit(player_img, player_rect)

        
        draw_score()

        update_high_score()

        pygame.display.flip()
        clock.tick(60)

    save_high_score()
    pygame.quit()


if __name__ == "__main__":
    main()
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


stars = [[random.randint(0, MAP_WIDTH), random.randint(0, MAP_HEIGHT), random.randint(1, MAP_WIDTH)] for _ in range(NUM_STARS)]


def load_and_resize(image_path, size):
    return pygame.transform.scale(pygame.image.load(image_path), size)

player_right_img = load_and_resize("player.png", (50, 50))
player_left_img = load_and_resize("player_left.png", (50, 50))
enemy_img = load_and_resize("enemy.png", (40, 40))


player_img = player_right_img


player_speed = 5


player_direction = 1

(MAP_WIDTH // 2, MAP_HEIGHT // 2)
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
            
            star[0] = random.randint(0, MAP_WIDTH)  
            star[1] = random.randint(0, MAP_HEIGHT)
            
            star[2] = MAP_WIDTH  

        
        sx = int((star[0] - camera_x) * (WIDTH / star[2]) + WIDTH // 2)
        sy = int((star[1] - camera_y) * (WIDTH / star[2]) + HEIGHT // 2)

        
        size = max(1, int(5 * (1 - star[2] / MAP_WIDTH)))

        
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
       
        if self.length < self.max_length:  
            self.length += self.growth_rate  
        self.lifetime -= 1  
        if self.lifetime <= 0:  
            self.active = False  

    def strike(self):
        global score, player_xp
        
        hitbox = pygame.Rect(self.x, self.y - self.width // 2, self.length * self.direction, self.width)
        for e in enemy[:]:  
            if e.rect.colliderect(hitbox):  
                enemy.remove(e)  
                score += 10  
                player_xp += 20  

    def draw(self):
        
        pygame.draw.line(screen, (255, 0, 0),  
                         (self.x - camera_x, self.y - camera_y),  
                         (self.x + self.length * self.direction - camera_x, self.y - camera_y), 
                         self.width)  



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


def draw_xp_bar():
    global player_xp, xp_to_level_up, player_level
    
    if player_xp >= xp_to_level_up:
        player_xp -= xp_to_level_up  
        player_level += 1  

    bar_width = 200  
    bar_height = 20  
    x, y = 10, HEIGHT - bar_height - 40  
    xp_ratio = player_xp / xp_to_level_up   

    
    pygame.draw.rect(screen, (50, 50, 50), (x, y, bar_width, bar_height))
    
    
    pygame.draw.rect(screen, (0, 0, 255), (x, y, bar_width * xp_ratio, bar_height))
    
    
    pygame.draw.rect(screen, (255, 255, 255), (x, y, bar_width, bar_height), 2)

    
    font = pygame.font.SysFont("Arial", 24)
    
    level_text = font.render(f"Level: {player_level}", True, (255, 255, 255))
    
   
    screen.blit(level_text, (x + bar_width + 10, y - 2))


enemy = []


def handle_enemies():
    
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

    
    if moved:
        trails.append((player_rect.centerx, player_rect.centery, pygame.time.get_ticks()))


    
    camera_x = max(0, min(player_rect.centerx - WIDTH // 2, MAP_WIDTH - WIDTH))
    camera_y = max(0, min(player_rect.centery - HEIGHT // 2, MAP_HEIGHT - HEIGHT))


def draw_trails():
   
    current_time = pygame.time.get_ticks()

    
    for x, y, timestamp in trails[:]:
        
        if current_time - timestamp > 500:
            
            trails.remove((x, y, timestamp))
        else:
            
            alpha = 255 - ((current_time - timestamp) / 500) * 255  

           
            trail_surface = pygame.Surface((10, 10), pygame.SRCALPHA)

            
            trail_surface.fill((0, 0, 255, alpha))

            
            screen.blit(trail_surface, (x - 5 - camera_x, y - 5 - camera_y))



def check_player_death():
    
    global player_health
    
    
    for e in enemy:
        if player_rect.colliderect(e.rect):  
            player_health -= 10  
            enemy.remove(e)  

            
            if player_health <= 0:
                return True  

    
    return False


def draw_health_bar():
    
    bar_width = 200
    bar_height = 20
    
    
    x, y = 10, HEIGHT - bar_height - 10

    
    health_ratio = player_health / 100  

  
    pygame.draw.rect(screen, (255, 0, 0), (x, y, bar_width, bar_height))

    
    pygame.draw.rect(screen, (255, 255, 255), (x, y, bar_width, bar_height), 2)


def game_over_menu():
    
    font = pygame.font.SysFont("Arial", 60)
    
    game_over_text = font.render("GAME OVER", True, (255, 0, 0))
    
    screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 4))

    
    font = pygame.font.SysFont("Arial", 30)
   
    restart_text = font.render("Press R to Restart", True, (255, 255, 255))
   
    exit_text = font.render("Press ESC to Exit", True, (255, 255, 255))

    
    screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2))
    
    screen.blit(exit_text, (WIDTH // 2 - exit_text.get_width() // 2, HEIGHT // 2 + 40))

    pygame.display.flip()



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

        
        if player_health <= 0:
            game_over_menu()
            keys = pygame.key.get_pressed()
            
            if keys[pygame.K_r]:
                main()
            
            elif keys[pygame.K_ESCAPE]:
                running = False
            
            continue

        
        keys = pygame.key.get_pressed()
        handle_movement(keys)

        
        handle_enemies()

        
        for vision in heat_visions[:]:
            vision.expand()  
            vision.strike()  
            vision.draw()  
            if not vision.active:
                
                heat_visions.remove(vision)

      
        if heat_vision_cooldown > 0:
            heat_vision_cooldown -= 1

        
        draw_trails()

       
        screen.blit(player_img, (player_rect.x - camera_x, player_rect.y - camera_y))

        
        draw_score()
        draw_health_bar()
        draw_xp_bar()

        
        if check_player_death():
        
            save_high_score()
            game_over_menu()

        
        pygame.display.flip()

        
        clock.tick(60)

    
    pygame.quit()


if __name__ == "__main__":
    main()


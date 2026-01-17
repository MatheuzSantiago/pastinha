import pygame
import random
import math


pygame.init()


WIDTH, HEIGHT = 1200, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ataque de Onda Mágica")


WHITE = (255, 255, 255)
purple = (160, 32, 240)


clock = pygame.time.Clock()


player_img = pygame.image.load("player.png")
player_rect = player_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))
player_speed = 5


enemy_img = pygame.image.load("enemy.png")
enemies = []

player_img = pygame.transform.scale(player_img, (50, 50))
enemy_img = pygame.transform.scale(enemy_img, (40, 40))


def spawn_enemy():
    x, y = random.choice([(random.randint(0, WIDTH), random.choice([0, HEIGHT])),
                           (random.choice([0, WIDTH]), random.randint(0, HEIGHT))])
    enemies.append(pygame.Rect(x, y, 40, 40))


class MagicWave:
    def __init__(self, x, y):
        self.x = x  
        self.y = y  
        self.radius = 10  
        self.max_radius = 150 
        self.growth_speed = 6  
        self.active = True  

    def expand(self):
        
        max_radius = min(self.x, WIDTH - self.x, self.y, HEIGHT - self.y)
        if self.radius < max_radius:
            self.radius += self.growth_speed
        else:
            self.active = False  

    def draw(self):
        pygame.draw.circle(screen, purple, (self.x, self.y), self.radius, 2)


magic_waves = []
wave_cooldown = 0


running = True
while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]: player_rect.x -= player_speed
    if keys[pygame.K_RIGHT]: player_rect.x += player_speed
    if keys[pygame.K_UP]: player_rect.y -= player_speed
    if keys[pygame.K_DOWN]: player_rect.y += player_speed

    
    if random.randint(1, 100) == 1:
        spawn_enemy()


    for enemy in enemies:
        screen.blit(enemy_img, enemy)

    
    if wave_cooldown == 0:
        
        magic_waves.append(MagicWave(player_rect.centerx, player_rect.centery))
        wave_cooldown = 60  

   
    if wave_cooldown > 0:
        wave_cooldown -= 1

   
    for wave in magic_waves[:]:
        wave.expand()
        wave.draw()

        
        for enemy in enemies[:]:
            if math.hypot(enemy.centerx - wave.x, enemy.centery - wave.y) < wave.radius:
                enemies.remove(enemy)  

        
        if not wave.active:
            magic_waves.remove(wave)

    screen.blit(player_img, player_rect)

    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
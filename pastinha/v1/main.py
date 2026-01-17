import pygame
import random

pygame.init()


WIDTH, HEIGHT = 800, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Παρασκευή 13")


WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 0, 0)


FONT = pygame.font.Font(None, 36)


MENU = "menu"
PLAYING = "playing"
GAME_OVER = "game_over"
game_state = MENU


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 40))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.speed = 5

    def update(self, keys):
        if keys[pygame.K_w]:
            self.rect.y -= self.speed
        if keys[pygame.K_s]:
            self.rect.y += self.speed
        if keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_d]:
            self.rect.x += self.speed

        
        self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x))
        self.rect.y = max(0, min(HEIGHT - self.rect.height, self.rect.y))


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill(RED)
        
        while True:
            self.rect = self.image.get_rect(center=(random.randint(0, WIDTH), random.randint(0, HEIGHT)))
            if pygame.math.Vector2(self.rect.center).distance_to(player.rect.center) > 100:
                break  
        
        self.speed = 2

    def update(self, player):
        direction = pygame.math.Vector2(player.rect.center) - pygame.math.Vector2(self.rect.center)
        if direction.length() > 0:
            direction = direction.normalize() * self.speed
            self.rect.x += direction.x
            self.rect.y += direction.y

player = Player()
player_group = pygame.sprite.GroupSingle(player)
enemies = pygame.sprite.Group()


for _ in range(5):
    enemies.add(Enemy())

def draw_menu():
    SCREEN.fill(BLACK)
    title_text = FONT.render("Παρασκευή 13", True, WHITE)
    start_text = FONT.render("Pressione ENTER para Jogar", True, WHITE)
    exit_text = FONT.render("Pressione ESC para Sair", True, WHITE)

    SCREEN.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, HEIGHT // 3))
    SCREEN.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, HEIGHT // 2))
    SCREEN.blit(exit_text, (WIDTH // 2 - exit_text.get_width() // 2, HEIGHT // 2 + 40))


def draw_game_over():
    SCREEN.fill(BLACK)
    game_over_text = FONT.render("Game Over!", True, RED)
    retry_text = FONT.render("Pressione R para Reiniciar", True, WHITE)
    menu_text = FONT.render("Pressione ESC para Voltar ao Menu", True, WHITE)
    
    SCREEN.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 3))
    SCREEN.blit(retry_text, (WIDTH // 2 - retry_text.get_width() // 2, HEIGHT // 2))
    SCREEN.blit(menu_text, (WIDTH // 2 - menu_text.get_width() // 2, HEIGHT // 2 + 40))


def main():
    global game_state
    clock = pygame.time.Clock()
    
    running = True
    while running:
        SCREEN.fill(BLACK)

       
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:  
            running = False

        if game_state == MENU:
            draw_menu()
            if keys[pygame.K_RETURN]:  
                game_state = PLAYING
                player.rect.center = (WIDTH // 2, HEIGHT // 2)
                enemies.empty()
                for _ in range(5):
                    enemies.add(Enemy())

        elif game_state == PLAYING:
            player_group.update(keys)
            enemies.update(player)

            
            if pygame.sprite.spritecollide(player, enemies, False):  
                game_state = GAME_OVER  
            
           
            player_group.draw(SCREEN)
            enemies.draw(SCREEN)

        elif game_state == GAME_OVER:
            draw_game_over()
            if keys[pygame.K_r]:  
                game_state = PLAYING
                player.rect.center = (WIDTH // 2, HEIGHT // 2)
                enemies.empty()
                for _ in range(5):
                    enemies.add(Enemy())
            elif keys[pygame.K_ESCAPE]:  
                game_state = MENU

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
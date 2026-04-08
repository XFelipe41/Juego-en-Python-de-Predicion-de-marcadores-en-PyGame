import pygame
import random

pygame.init()

width, height = 800, 600
screen = pygame.display.set_mode((width, height))
clock = pygame.time.Clock()

# Colores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)

# Cancha
def draw_field():
    pygame.draw.rect(screen, WHITE, (100, 100, 600, 400), 2)  # Cancha
    pygame.draw.circle(screen, WHITE, (400, 300), 50, 2)       # Círculo central

# Bola
class Ball:
    def __init__(self):
        self.x = random.randint(100, 700)
        self.y = random.randint(100, 500)
        self.radius = 10
        self.speed_x = random.choice([-2, 2])
        self.speed_y = random.choice([-2, 2])

    def move(self):
        self.x += self.speed_x
        self.y += self.speed_y

        # Rebotar en los bordes
        if self.x <= 100 or self.x >= 700:
            self.speed_x *= -1
        if self.y <= 100 or self.y >= 500:
            self.speed_y *= -1

    def draw(self):
        pygame.draw.circle(screen, RED, (self.x, self.y), self.radius)

# Crear bolas
balls = [Ball() for _ in range(5)]

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill(BLACK)
    draw_field()

    for ball in balls:
        ball.move()
        ball.draw()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
import pygame
import sys
import random
import math

# Inicializar pygame
pygame.init()

# Configuración de la pantalla
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Fútbol Rebote")

# Colores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PURPLE = (102, 0, 153)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# Carga de imágenes
try:
    benfica_img = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.circle(benfica_img, RED, (20, 20), 20)
    barcelona_img = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.circle(barcelona_img, BLUE, (20, 20), 20)
    
    # Texto para los escudos
    font_small = pygame.font.SysFont("Arial", 10)
    benfica_text = font_small.render("SLB", True, WHITE)
    barcelona_text = font_small.render("FCB", True, WHITE)
    
    # Centrar texto en los círculos
    benfica_text_rect = benfica_text.get_rect(center=(20, 20))
    barcelona_text_rect = barcelona_text.get_rect(center=(20, 20))
    
    benfica_img.blit(benfica_text, benfica_text_rect)
    barcelona_img.blit(barcelona_text, barcelona_text_rect)
except:
    print("Error al cargar las imágenes. Usando círculos simples.")
    benfica_img = None
    barcelona_img = None

# Configuración del juego
circle_radius = 200
circle_center = (WIDTH // 2, HEIGHT // 2)
ball_radius = 20
rotation_speed = 1  # grados por frame
arc_angle = 45  # ángulo de apertura del arco en grados

# Clase para las bolas
class Ball:
    def __init__(self, image, color):
        self.x = circle_center[0] + random.randint(-100, 100)
        self.y = circle_center[1] + random.randint(-100, 100)
        self.dx = random.choice([-2, -1.5, 1.5, 2])
        self.dy = random.choice([-2, -1.5, 1.5, 2])
        self.radius = ball_radius
        self.image = image
        self.color = color
        self.score = 0
    
    def move(self):
        self.x += self.dx
        self.y += self.dy
        
        # Calcula la distancia desde el centro del círculo
        distance = math.sqrt((self.x - circle_center[0])**2 + (self.y - circle_center[1])**2)
        
        # Si la bola está cerca del borde
        if distance > circle_radius - self.radius:
            # Calcula el ángulo actual de la bola respecto al centro
            angle = math.degrees(math.atan2(self.y - circle_center[1], self.x - circle_center[0]))
            angle = (angle + 360) % 360
            
            # Ajusta respecto a la rotación actual
            relative_angle = (angle - current_rotation + 360) % 360
            
            # Verifica si la bola está en el arco
            if relative_angle < arc_angle:
                # La bola ha salido por el arco, sumar punto
                self.score += 1
                # Reposicionar la bola en una posición aleatoria dentro del círculo
                angle_rad = random.uniform(0, 2 * math.pi)
                distance = random.uniform(0, circle_radius - 2 * self.radius)
                self.x = circle_center[0] + distance * math.cos(angle_rad)
                self.y = circle_center[1] + distance * math.sin(angle_rad)
                # Cambiar la dirección para hacerlo más interesante
                self.dx = random.choice([-2, -1.5, 1.5, 2])
                self.dy = random.choice([-2, -1.5, 1.5, 2])
            else:
                # Rebote normal en el borde
                normal_x = self.x - circle_center[0]
                normal_y = self.y - circle_center[1]
                length = math.sqrt(normal_x**2 + normal_y**2)
                normal_x /= length
                normal_y /= length
                
                # Ajustar la posición para que esté dentro del círculo
                self.x = circle_center[0] + (circle_radius - self.radius) * normal_x
                self.y = circle_center[1] + (circle_radius - self.radius) * normal_y
                
                # Calcular la reflexión de la velocidad
                dot_product = self.dx * normal_x + self.dy * normal_y
                self.dx -= 2 * dot_product * normal_x
                self.dy -= 2 * dot_product * normal_y
    
    def draw(self):
        if self.image:
            image_rect = self.image.get_rect()
            image_rect.center = (int(self.x), int(self.y))
            screen.blit(self.image, image_rect)
        else:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

# Crear las bolas
benfica_ball = Ball(benfica_img, RED)
barcelona_ball = Ball(barcelona_img, BLUE)

# Variables para control del tiempo y rotación
clock = pygame.time.Clock()
current_rotation = 0
game_time = 90  # segundos
start_time = pygame.time.get_ticks()
font = pygame.font.SysFont("Arial", 32)

# Bucle principal del juego
running = True
while running:
    # Calcular tiempo restante
    elapsed_seconds = (pygame.time.get_ticks() - start_time) // 1000
    remaining_time = max(0, game_time - elapsed_seconds)
    
    # Finalizar juego si se acaba el tiempo
    if remaining_time <= 0 and game_time > 0:
        # Mostrar resultados finales
        game_time = 0
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    # Actualizar rotación
    current_rotation = (current_rotation + rotation_speed) % 360
    
    # Mover las bolas si el juego sigue activo
    if game_time > 0:
        benfica_ball.move()
        barcelona_ball.move()
    
    # Dibujar todo
    screen.fill(PURPLE)
    
    # Dibujar círculo central
    pygame.draw.circle(screen, WHITE, circle_center, circle_radius, 5)
    
    # Dibujar arco (apertura)
    arc_start = math.radians(current_rotation)
    arc_end = math.radians(current_rotation + arc_angle)
    pygame.draw.arc(screen, PURPLE, (
        circle_center[0] - circle_radius,
        circle_center[1] - circle_radius,
        circle_radius * 2,
        circle_radius * 2
    ), arc_start, arc_end, 6)
    
    # Dibujar las bolas
    benfica_ball.draw()
    barcelona_ball.draw()
    
    # Mostrar puntuación y tiempo
    score_text = font.render(f"Benfica {benfica_ball.score} - {barcelona_ball.score} Barcelona", True, WHITE)
    time_text = font.render(f"Tiempo: {remaining_time}s", True, WHITE)
    
    screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 20))
    screen.blit(time_text, (WIDTH // 2 - time_text.get_width() // 2, 60))
    
    # Mostrar mensaje de fin de juego
    if game_time == 0:
        winner_text = ""
        if benfica_ball.score > barcelona_ball.score:
            winner_text = "¡Benfica gana!"
        elif barcelona_ball.score > benfica_ball.score:
            winner_text = "¡Barcelona gana!"
        else:
            winner_text = "¡Empate!"
        
        game_over_text = font.render(winner_text, True, WHITE)
        restart_text = font.render("Presiona ESC para salir", True, WHITE)
        
        screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 50))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 20))
    
    pygame.display.flip()
    clock.tick(60)

# Salir del juego
pygame.quit()
sys.exit()
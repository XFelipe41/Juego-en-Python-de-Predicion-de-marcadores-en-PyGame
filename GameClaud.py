import pygame
import sys
import random
import math
import os

# Inicializar pygame
pygame.init()

# Configuración de la pantalla para TikTok (9:16)
# Detectar la resolución de la pantalla y ajustar manteniendo proporción
display_info = pygame.display.Info()
SCREEN_HEIGHT = min(display_info.current_h - 50, 900)  # Limitar altura máxima
SCREEN_WIDTH = int(SCREEN_HEIGHT * 9/16)  # Proporción 9:16 para TikTok

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Fútbol Rebote TikTok")

# Colores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PURPLE = (102, 0, 153)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GRAY = (50, 50, 50)

# Parámetros configurables (puedes modificar estos valores)
CIRCLE_SPEED = 1.2           # Velocidad de rotación del círculo (grados por frame)
BALL_SPEED = 3.5             # Velocidad base de las bolas
ARC_ANGLE = 25               # Ángulo de la apertura (más pequeño = más difícil)
GAME_DURATION = 90           # Duración en segundos
CIRCLE_THICKNESS = 8         # Grosor del círculo
USE_CUSTOM_LOGOS = False     # Cambiar a True para usar logos personalizados
USE_GOAL_ARC = False         # Cambiar a True para mostrar arco de fútbol en la salida

# Directorios para archivos personalizados
LOGO_DIR = "logos"           # Directorio para logos de equipos
ASSETS_DIR = "assets"        # Directorio para otros gráficos (arco, etc)

# Crear directorios si no existen
os.makedirs(LOGO_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)

# Configuración del juego
circle_radius = int(SCREEN_HEIGHT * 0.25)  # Radio proporcional a la altura
circle_center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
ball_radius = int(SCREEN_HEIGHT * 0.03)    # Radio de la bola proporcional

# Clase para las bolas
class Ball:
    def __init__(self, team_name, color, position=None):
        self.team_name = team_name
        self.color = color
        
        # Posición inicial
        if position:
            self.x, self.y = position
        else:
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(0, circle_radius - 2 * ball_radius)
            self.x = circle_center[0] + distance * math.cos(angle)
            self.y = circle_center[1] + distance * math.sin(angle)
        
        # Velocidad inicial
        angle = random.uniform(0, 2 * math.pi)
        self.dx = BALL_SPEED * math.cos(angle)
        self.dy = BALL_SPEED * math.sin(angle)
        
        self.radius = ball_radius
        self.score = 0
        self.logo = None
        
        # Cargar logo si existe
        logo_path = os.path.join(LOGO_DIR, f"{team_name}.png")
        if os.path.exists(logo_path) and USE_CUSTOM_LOGOS:
            try:
                original_logo = pygame.image.load(logo_path).convert_alpha()
                # Redimensionar logo para que encaje en la bola
                logo_size = int(ball_radius * 1.8)
                self.logo = pygame.transform.scale(original_logo, (logo_size, logo_size))
            except:
                print(f"Error al cargar el logo de {team_name}")
    
    def move(self, other_ball):
        # Aplicar velocidad
        self.x += self.dx
        self.y += self.dy
        
        # Comprobar colisión con la otra bola
        if other_ball:
            self.check_collision(other_ball)
        
        # Comprobar límites del círculo
        distance = math.sqrt((self.x - circle_center[0])**2 + (self.y - circle_center[1])**2)
        
        if distance > circle_radius - self.radius:
            angle = math.degrees(math.atan2(self.y - circle_center[1], self.x - circle_center[0]))
            angle = (angle + 360) % 360
            
            # Calcular ángulo relativo a la posición actual del arco
            relative_angle = (angle - current_rotation + 360) % 360
            
            if relative_angle < ARC_ANGLE:
                # Punto - la bola salió por la apertura
                self.score += 1
                
                # Reposicionar en una ubicación aleatoria
                angle_rad = random.uniform(0, 2 * math.pi)
                distance = random.uniform(0, circle_radius - 2 * self.radius)
                self.x = circle_center[0] + distance * math.cos(angle_rad)
                self.y = circle_center[1] + distance * math.sin(angle_rad)
                
                # Reiniciar velocidad en dirección aleatoria
                new_angle = random.uniform(0, 2 * math.pi)
                self.dx = BALL_SPEED * math.cos(new_angle)
                self.dy = BALL_SPEED * math.sin(new_angle)
            else:
                # Rebote en el borde del círculo
                normal_x = self.x - circle_center[0]
                normal_y = self.y - circle_center[1]
                length = math.sqrt(normal_x**2 + normal_y**2)
                normal_x /= length
                normal_y /= length
                
                # Ajustar posición para que esté dentro del círculo
                self.x = circle_center[0] + (circle_radius - self.radius - 1) * normal_x
                self.y = circle_center[1] + (circle_radius - self.radius - 1) * normal_y
                
                # Calcular rebote con mejor física
                dot_product = self.dx * normal_x + self.dy * normal_y
                self.dx = (self.dx - 2 * dot_product * normal_x) * 0.99  # 99% de energía conservada
                self.dy = (self.dy - 2 * dot_product * normal_y) * 0.99
    
    def check_collision(self, other):
        # Calcular distancia entre centros
        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        # Comprobar si hay colisión
        if distance < self.radius + other.radius:
            # Evitar división por cero
            if distance == 0:
                angle = random.uniform(0, 2 * math.pi)
                nx, ny = math.cos(angle), math.sin(angle)
            else:
                nx, ny = dx/distance, dy/distance
                
            # Calcular la cantidad de superposición
            overlap = (self.radius + other.radius - distance) / 2.0
            
            # Separar las bolas
            self.x -= overlap * nx
            self.y -= overlap * ny
            other.x += overlap * nx
            other.y += overlap * ny
            
            # Calcular componentes de velocidad a lo largo de la normal de colisión
            v1n = self.dx * nx + self.dy * ny
            v2n = other.dx * nx + other.dy * ny
            
            # Calcular nuevas velocidades (conservación de momento e impulso)
            v1n_new = v2n
            v2n_new = v1n
            
            # Convertir de nuevo a vectores velocidad
            v1n_vec_x = v1n_new * nx
            v1n_vec_y = v1n_new * ny
            v2n_vec_x = v2n_new * nx
            v2n_vec_y = v2n_new * ny
            
            # Calcular componentes tangenciales (que no cambian)
            v1t_x = self.dx - v1n * nx
            v1t_y = self.dy - v1n * ny
            v2t_x = other.dx - v2n * nx
            v2t_y = other.dy - v2n * ny
            
            # Actualizar velocidades
            self.dx = v1n_vec_x + v1t_x
            self.dy = v1n_vec_y + v1t_y
            other.dx = v2n_vec_x + v2t_x
            other.dy = v2n_vec_y + v2t_y
    
    def draw(self):
        if self.logo:
            # Dibujar logo centrado en la posición de la bola
            logo_rect = self.logo.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(self.logo, logo_rect)
        else:
            # Dibujar círculo con el color del equipo
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
            
            # Añadir un efecto de brillo
            pygame.draw.circle(screen, (min(255, self.color[0] + 50), 
                                       min(255, self.color[1] + 50), 
                                       min(255, self.color[2] + 50)), 
                               (int(self.x), int(self.y)), int(self.radius * 0.7))

# Cargar arco de fútbol para la salida
goal_image = None
if USE_GOAL_ARC:
    goal_path = os.path.join(ASSETS_DIR, "goal.png")
    if os.path.exists(goal_path):
        try:
            original_goal = pygame.image.load(goal_path).convert_alpha()
            goal_width = int(math.sin(math.radians(ARC_ANGLE)) * circle_radius * 2)
            goal_height = int(goal_width * 0.6)  # Proporción del arco
            goal_image = pygame.transform.scale(original_goal, (goal_width, goal_height))
        except:
            print("Error al cargar la imagen del arco")

# Crear las bolas con nombres de equipos
team1_ball = Ball("team1", RED)
team2_ball = Ball("team2", BLUE)

# Variables de control
clock = pygame.time.Clock()
current_rotation = 0  # Ángulo actual de rotación
target_rotation = 0   # Ángulo objetivo para suavizado
rotation_smoothness = 0.2  # Factor de suavizado (0.1 = muy suave, 1 = sin suavizado)
start_time = pygame.time.get_ticks()
game_active = True

# Fuentes para el marcador
score_font = pygame.font.SysFont("Arial", int(SCREEN_HEIGHT * 0.08))
time_font = pygame.font.SysFont("Arial", int(SCREEN_HEIGHT * 0.05))
team_font = pygame.font.SysFont("Arial", int(SCREEN_HEIGHT * 0.04))

# Bucle principal
running = True
while running:
    elapsed_seconds = (pygame.time.get_ticks() - start_time) // 1000
    remaining_time = max(0, GAME_DURATION - elapsed_seconds)
    
    # Control de tiempo
    if remaining_time <= 0 and game_active:
        game_active = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    # Actualizar rotación con giro en sentido horario (valores negativos)
    if game_active:
        target_rotation = (target_rotation - CIRCLE_SPEED) % 360
        
    # Suavizado de la rotación
    angle_diff = ((target_rotation - current_rotation) + 180) % 360 - 180
    current_rotation = (current_rotation + angle_diff * rotation_smoothness) % 360
    
    if game_active:
        # Mover las bolas y comprobar colisiones
        team1_ball.move(team2_ball)
        team2_ball.move(team1_ball)
    
    # Rellenar el fondo
    screen.fill(PURPLE)
    
    # Dibujar círculo blanco con borde grueso
    pygame.draw.circle(screen, WHITE, circle_center, circle_radius, CIRCLE_THICKNESS)
    
    # Dibujar arco de salida
    arc_start = math.radians(current_rotation)
    arc_end = math.radians(current_rotation + ARC_ANGLE)
    
    # Rellenar arco con color de fondo
    pygame.draw.arc(screen, PURPLE, (
        circle_center[0] - circle_radius,
        circle_center[1] - circle_radius,
        circle_radius * 2,
        circle_radius * 2
    ), arc_start, arc_end, CIRCLE_THICKNESS + 2)
    
    # Dibujar arco de fútbol en la salida si está habilitado
    if USE_GOAL_ARC and goal_image:
        # Calcular posición del centro del arco
        arc_center_angle = math.radians(current_rotation + ARC_ANGLE / 2)
        arc_center_x = circle_center[0] + circle_radius * math.cos(arc_center_angle)
        arc_center_y = circle_center[1] + circle_radius * math.sin(arc_center_angle)
        
        # Rotar la imagen del arco para que coincida con la apertura
        rotated_goal = pygame.transform.rotate(goal_image, 90 - (current_rotation + ARC_ANGLE / 2))
        goal_rect = rotated_goal.get_rect(center=(arc_center_x, arc_center_y))
        screen.blit(rotated_goal, goal_rect)
    
    # Dibujar las bolas
    team1_ball.draw()
    team2_ball.draw()
    
    # Diseño mejorado del marcador
    # Fondo semi-transparente del marcador
    score_panel_height = int(SCREEN_HEIGHT * 0.15)
    score_panel_width = int(SCREEN_WIDTH * 0.9)
    score_panel = pygame.Surface((score_panel_width, score_panel_height), pygame.SRCALPHA)
    score_panel.fill((0, 0, 0, 180))  # Negro semi-transparente
    
    # Posición del panel en la parte superior de la pantalla
    score_panel_rect = score_panel.get_rect(center=(SCREEN_WIDTH // 2, score_panel_height // 2 + 10))
    screen.blit(score_panel, score_panel_rect)
    
    # Línea divisoria vertical en el marcador
    pygame.draw.line(screen, WHITE, 
                     (SCREEN_WIDTH // 2, 20), 
                     (SCREEN_WIDTH // 2, score_panel_height - 10),
                     2)
    
    # Mostrar puntuación numérica grande sin nombres de equipos
    score1_text = score_font.render(f"{team1_ball.score}", True, RED)
    score2_text = score_font.render(f"{team2_ball.score}", True, BLUE)
    
    # Posicionar puntuaciones en ambos lados del marcador
    screen.blit(score1_text, (SCREEN_WIDTH // 2 - score1_text.get_width() - 20, 25))
    screen.blit(score2_text, (SCREEN_WIDTH // 2 + 20, 25))
    
    # Mostrar tiempo restante
    if game_active:
        time_text = time_font.render(f"{remaining_time}s", True, WHITE)
    else:
        time_text = time_font.render("Tiempo: 0s", True, WHITE)
    
    time_x = SCREEN_WIDTH // 2 - time_text.get_width() // 2
    time_y = score_panel_height - time_text.get_height() - 5
    screen.blit(time_text, (time_x, time_y))
    
    # Pantalla de fin de juego
    if not game_active:
        # Panel semitransparente para el resultado final
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        # Determinar ganador
        result_color = WHITE
        if team1_ball.score > team2_ball.score:
            result_text = "EQUIPO ROJO GANA"
            result_color = RED
        elif team2_ball.score > team1_ball.score:
            result_text = "EQUIPO AZUL GANA"
            result_color = BLUE
        else:
            result_text = "EMPATE"
        
        # Panel de resultado
        result_height = int(SCREEN_HEIGHT * 0.3)
        result_width = int(SCREEN_WIDTH * 0.9)
        result_panel = pygame.Surface((result_width, result_height), pygame.SRCALPHA)
        result_panel.fill((50, 50, 50, 230))
        
        # Borde del panel
        result_rect = pygame.Rect(0, 0, result_width, result_height)
        pygame.draw.rect(result_panel, result_color, result_rect, 4, border_radius=20)
        
        # Posición del panel en el centro de la pantalla
        result_panel_pos = (SCREEN_WIDTH // 2 - result_width // 2, 
                           SCREEN_HEIGHT // 2 - result_height // 2)
        screen.blit(result_panel, result_panel_pos)
        
        # Mostrar textos de resultado
        title_font = pygame.font.SysFont("Arial", int(SCREEN_HEIGHT * 0.06))
        result_font = pygame.font.SysFont("Arial", int(SCREEN_HEIGHT * 0.07))
        instruction_font = pygame.font.SysFont("Arial", int(SCREEN_HEIGHT * 0.04))
        
        title_text = title_font.render("RESULTADO FINAL", True, WHITE)
        result_rendered = result_font.render(result_text, True, result_color)
        score_final = result_font.render(f"{team1_ball.score} - {team2_ball.score}", True, WHITE)
        instruction = instruction_font.render("Presiona ESC para salir", True, WHITE)
        
        # Posicionar textos
        title_y = SCREEN_HEIGHT // 2 - result_height // 2 + 20
        result_y = title_y + title_text.get_height() + 15
        score_y = result_y + result_rendered.get_height() + 10
        instr_y = score_y + score_final.get_height() + 15
        
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, title_y))
        screen.blit(result_rendered, (SCREEN_WIDTH // 2 - result_rendered.get_width() // 2, result_y))
        screen.blit(score_final, (SCREEN_WIDTH // 2 - score_final.get_width() // 2, score_y))
        screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, instr_y))
    
    # Actualizar pantalla
    pygame.display.flip()
    clock.tick(60)  # Mantener a 60 FPS para movimiento fluido

pygame.quit()
sys.exit()
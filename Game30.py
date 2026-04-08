import pygame
import sys
import random
import math
import os

# Inicializar pygame
pygame.init()

# Configuración de pantalla
SCREEN_HEIGHT = 900
SCREEN_WIDTH = int(SCREEN_HEIGHT * 9 / 16)
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Partido de Champions")

# Configuración de rendimiento
clock = pygame.time.Clock()
FPS = 120

# Paleta de colores - AQUÍ PUEDES CAMBIAR EL COLOR DE FONDO Y OTROS COLORES
COLORS = {
    "fondo": (31, 46, 144  ),  # Color de fondo (RGB) - Cámbialo aquí
    "blanco": (255, 255, 255),
    "rojo": (200, 30, 30),
    "azul": (30, 30, 200),
    "gris": (100, 100, 100)  # Nuevo color para el marcador
}

# Parámetros del círculo - AQUÍ PUEDES AJUSTAR EL TAMAÑO Y GROSOR DEL CÍRCULO
CIRCULO = {
    "radio": int(SCREEN_HEIGHT * 0.28),  # Tamaño del círculo - Modifica el 0.28 para hacerlo más grande/pequeño
    "grosor": 11,  # Grosor de la línea del círculo
    "vel_rotacion": 0.5,  # Velocidad de rotación del arco - Aumenta/disminuye este valor
    "y_offset": 100,  # Desplazamiento vertical del círculo
    "apertura": 40  # Apertura del arco en grados
}

# Configuración física - AQUÍ PUEDES CAMBIAR LA VELOCIDAD DE LAS BOLAS
VELOCIDAD_BASE = 2.5  # Velocidad de las bolas - Aumenta/disminuye este valor
AMORTIGUACION = 0.97  # Factor de amortiguación en colisiones (0.0 a 1.0)

# Duración del partido en segundos (90 minutos)
DURACION_PARTIDO = 90

# Centros y posiciones
centro_circulo = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + CIRCULO["y_offset"])

class Balon:
    def __init__(self, equipo, archivo_logo):
        self.equipo = equipo
        # AQUÍ PUEDES CAMBIAR EL TAMAÑO DE LOS LOGOS EN EL CAMPO DE JUEGO
        self.logo = self.cargar_logo(archivo_logo, (60, 60))  # Tamaño de logos en el juego
        # AQUÍ PUEDES CAMBIAR EL TAMAÑO DE LOS LOGOS EN EL MARCADOR
        self.logo_marcador = self.cargar_logo(archivo_logo, (80, 80))  # Tamaño de logos en el marcador
        self.radio = self.logo.get_width() // 2
        self.reset_posicion()
        self.puntos = 0
        
    def cargar_logo(self, archivo, tamano=(60, 60)):
        try:
            imagen = pygame.image.load(os.path.join("logos", archivo)).convert_alpha()
            return pygame.transform.smoothscale(imagen, tamano)
        except Exception as e:
            print(f"Error cargando logo: {e}")
            sys.exit()
            
    def reset_posicion(self):
        angulo = random.uniform(0, 2 * math.pi)
        distancia = random.uniform(0, CIRCULO["radio"] * 0.7)
        self.x = centro_circulo[0] + distancia * math.cos(angulo)
        self.y = centro_circulo[1] + distancia * math.sin(angulo)
        
        angulo_vel = random.uniform(0, 2 * math.pi)
        self.dx = VELOCIDAD_BASE * math.cos(angulo_vel)
        self.dy = VELOCIDAD_BASE * math.sin(angulo_vel)
    
    def actualizar(self, otro_balon, juego):
        self.x += self.dx
        self.y += self.dy
        self.manejar_colision(otro_balon)
        self.verificar_gol(juego)
        self.limites_circulo()
    
    def verificar_gol(self, juego):
        dx = self.x - centro_circulo[0]
        dy = self.y - centro_circulo[1]
        distancia = math.hypot(dx, dy)
        
        if distancia > CIRCULO["radio"] - self.radio:
            angulo = math.degrees(math.atan2(dy, dx))
            angulo_relativo = (angulo - juego.rotacion + 360) % 360
            
            if abs(angulo_relativo - 180) < CIRCULO["apertura"] / 2:
                self.puntos += 1
                self.reset_posicion()
    
    def manejar_colision(self, otro):
        dx = otro.x - self.x
        dy = otro.y - self.y
        distancia = math.hypot(dx, dy)
        
        if distancia < self.radio + otro.radio:
            if distancia == 0: return
            
            nx = dx / distancia
            ny = dy / distancia
            overlap = (self.radio + otro.radio - distancia) / 2
            
            self.x -= overlap * nx
            self.y -= overlap * ny
            
            v1 = (self.dx * nx + self.dy * ny)
            v2 = (otro.dx * nx + otro.dy * ny)
            impulso = 2 * (v2 - v1) / (1 + 1)
            
            self.dx += impulso * nx * AMORTIGUACION
            self.dy += impulso * ny * AMORTIGUACION
            otro.dx -= impulso * nx * AMORTIGUACION
            otro.dy -= impulso * ny * AMORTIGUACION
    
    def limites_circulo(self):
        dx = self.x - centro_circulo[0]
        dy = self.y - centro_circulo[1]
        distancia = math.hypot(dx, dy)
        
        if distancia > CIRCULO["radio"] - self.radio:
            angulo = math.atan2(dy, dx)
            self.x = centro_circulo[0] + (CIRCULO["radio"] - self.radio) * math.cos(angulo)
            self.y = centro_circulo[1] + (CIRCULO["radio"] - self.radio) * math.sin(angulo)
            
            normal = (dx / distancia, dy / distancia)
            dot = self.dx * normal[0] + self.dy * normal[1]
            self.dx = (self.dx - 2 * dot * normal[0]) * AMORTIGUACION
            self.dy = (self.dy - 2 * dot * normal[1]) * AMORTIGUACION
    
    def dibujar(self):
        screen.blit(self.logo, (int(self.x) - self.radio, int(self.y) - self.radio))

class Juego:
    def __init__(self):
        self.rotacion = 0
        self.cargar_elementos()
        self.iniciar_partido()
        self.fuente_equipo = pygame.font.SysFont("Arial", 22, bold=True)
        self.partido_finalizado = False
        
    def cargar_elementos(self):
        try:
            self.arco = pygame.image.load(os.path.join("assets", "arco.png")).convert_alpha()
            arco_width = int(2 * CIRCULO["radio"] * math.sin(math.radians(CIRCULO["apertura"] / 2)) * 1.2)
            arco_height = int(arco_width * 0.4)
            self.arco = pygame.transform.smoothscale(self.arco, (arco_width, arco_height))
            
            self.logo_uefa = pygame.image.load(os.path.join("assets", "uefa.png")).convert_alpha()
            # AQUÍ PUEDES CAMBIAR EL TAMAÑO DEL LOGO DE UEFA
            self.logo_uefa = pygame.transform.smoothscale(self.logo_uefa, (50, 50))
        except Exception as e:
            print(f"Error cargando assets: {e}")
            sys.exit()
        
    def iniciar_partido(self):
        self.balon_local = Balon("Benfica", "benfica.png")
        self.balon_visitante = Balon("Barcelona", "barcelona.png")
    
    def dibujar_interfaz(self, tiempo):
        # AQUÍ SE APLICA EL COLOR DE FONDO
        screen.fill(COLORS["fondo"])
        
        # Círculo y arco
        pygame.draw.circle(screen, COLORS["blanco"], centro_circulo, CIRCULO["radio"], CIRCULO["grosor"])
        
        angulo_arco = math.radians(self.rotacion - 90)
        pos_arco_x = centro_circulo[0] + CIRCULO["radio"] * math.cos(angulo_arco)
        pos_arco_y = centro_circulo[1] + CIRCULO["radio"] * math.sin(angulo_arco)
        
        arco_rotado = pygame.transform.rotate(self.arco, -self.rotacion)
        arco_rect = arco_rotado.get_rect(center=(pos_arco_x, pos_arco_y))
        screen.blit(arco_rotado, arco_rect)
        
        # Balones
        self.balon_local.dibujar()
        self.balon_visitante.dibujar()
        
        # Marcador estilo profesional
        self.dibujar_marcador(tiempo)
        
    def dibujar_marcador(self, tiempo):
        # Calcular el tiempo restringido a 90 minutos
        tiempo_mostrado = min(tiempo, DURACION_PARTIDO)
        
        # Panel de fondo gris - AQUÍ PUEDES AJUSTAR LA POSICIÓN DEL MARCADOR
        panel_width = 350
        panel_height = 140
        panel_x = SCREEN_WIDTH // 2 - panel_width // 2
        panel_y = 125  # Posición vertical del marcador - AUMENTA ESTE VALOR PARA BAJARLO MÁS
        
        # Fondo principal (gris) - SIN BORDES REDONDEADOS
        # pygame.draw.rect(screen, COLORS["gris"], (panel_x, panel_y, panel_width, panel_height))
        
        # Logo UEFA (pequeño encima del marcador)
        logo_uefa_y = panel_y - 20
        screen.blit(self.logo_uefa, (SCREEN_WIDTH // 2 - self.logo_uefa.get_width() // 2, logo_uefa_y))
        
        # Marcador central
        fuente_marcador = pygame.font.SysFont("Arial", 72, bold=True)
        marcador_texto = f"{self.balon_local.puntos}:{self.balon_visitante.puntos}"
        
        txt_marcador = fuente_marcador.render(marcador_texto, True, COLORS["blanco"])
        screen.blit(txt_marcador, (SCREEN_WIDTH // 2 - txt_marcador.get_width() // 2, panel_y + 20))
        
        # Tiempo
        fuente_tiempo = pygame.font.SysFont("Arial", 28, bold=True)
        tiempo_texto = f"{tiempo_mostrado}'"
        
        txt_tiempo = fuente_tiempo.render(tiempo_texto, True, COLORS["blanco"])
        screen.blit(txt_tiempo, (SCREEN_WIDTH // 2 - txt_tiempo.get_width() // 2, panel_y + 90))
        
        # Logos y nombres de equipos
        # Local - izquierda
        logo_local_x = panel_x + 20
        logo_local_y = panel_y + panel_height // 2 - self.balon_local.logo_marcador.get_height() // 2
        screen.blit(self.balon_local.logo_marcador, (logo_local_x, logo_local_y))
        
        # Texto del equipo local
        txt_local = self.fuente_equipo.render("Benfica", True, COLORS["blanco"])
        txt_local_x = logo_local_x + self.balon_local.logo_marcador.get_width() // 2 - txt_local.get_width() // 2
        screen.blit(txt_local, (txt_local_x, panel_y + panel_height - 30))
        
        # Visitante - derecha
        logo_visitante_x = panel_x + panel_width - 20 - self.balon_visitante.logo_marcador.get_width()
        logo_visitante_y = panel_y + panel_height // 2 - self.balon_visitante.logo_marcador.get_height() // 2
        screen.blit(self.balon_visitante.logo_marcador, (logo_visitante_x, logo_visitante_y))
        
        # Texto del equipo visitante
        txt_visitante = self.fuente_equipo.render("Barcelona", True, COLORS["blanco"])
        txt_visitante_x = logo_visitante_x + self.balon_visitante.logo_marcador.get_width() // 2 - txt_visitante.get_width() // 2
        screen.blit(txt_visitante, (txt_visitante_x, panel_y + panel_height - 30))
        
        # Mostrar mensaje de partido finalizado
        if self.partido_finalizado:
            fuente_fin = pygame.font.SysFont("Arial", 48, bold=True)
            txt_fin = fuente_fin.render("¡PARTIDO FINALIZADO!", True, COLORS["blanco"])
            fondo_mensaje = pygame.Surface((txt_fin.get_width() + 40, txt_fin.get_height() + 20))
            fondo_mensaje.set_alpha(200)
            fondo_mensaje.fill(COLORS["fondo"])
            
            screen.blit(fondo_mensaje, (SCREEN_WIDTH // 2 - fondo_mensaje.get_width() // 2, 
                                         SCREEN_HEIGHT // 2 - fondo_mensaje.get_height() // 2))
            screen.blit(txt_fin, (SCREEN_WIDTH // 2 - txt_fin.get_width() // 2, 
                                  SCREEN_HEIGHT // 2 - txt_fin.get_height() // 2))

    def actualizar(self, tiempo_actual):
        # Detener la actualización si el partido ha finalizado
        if tiempo_actual >= DURACION_PARTIDO:
            self.partido_finalizado = True
            return
            
        self.rotacion = (self.rotacion - CIRCULO["vel_rotacion"]) % 360
        self.balon_local.actualizar(self.balon_visitante, self)
        self.balon_visitante.actualizar(self.balon_local, self)

# Inicialización
juego = Juego()
tiempo_inicio = pygame.time.get_ticks()
ejecutando = True

while ejecutando:
    delta_tiempo = clock.tick(FPS)
    tiempo_actual = (pygame.time.get_ticks() - tiempo_inicio) // 1000
    
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                ejecutando = False
    
    juego.actualizar(tiempo_actual)
    juego.dibujar_interfaz(tiempo_actual)
    pygame.display.flip()

pygame.quit()
sys.exit()
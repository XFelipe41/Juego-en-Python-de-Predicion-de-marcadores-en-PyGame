import pygame
import sys
import random
import math
import os
from collections import deque

# Inicializar pygame
pygame.init()

# Configuración de pantalla
SCREEN_HEIGHT = 900
SCREEN_WIDTH = int(SCREEN_HEIGHT * 9 / 16)
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Partido de Champions - Edición Neón")

# Configuración de rendimiento
clock = pygame.time.Clock()
FPS = 120

# Paleta de colores - COLORES NEÓN PARA EFECTOS
COLORS = {
    "fondo": (10, 10, 20),  # Fondo oscuro para resaltar efectos neón
    "blanco": (255, 255, 255),
    "rojo": (255, 50, 50),
    "azul": (50, 50, 255),
    "gris": (100, 100, 100),
    "amarillo": (255, 255, 0),
    # Colores neón para el círculo y trazos
    "neon_rosa": (255, 0, 128),
    "neon_azul": (0, 191, 255),
    "neon_verde": (0, 255, 128),
    "neon_morado": (191, 0, 255),
    "neon_amarillo": (255, 255, 0),
    "neon_naranja": (255, 128, 0)
}

# Lista de colores neón para el efecto arcoíris
NEON_COLORS = [
    COLORS["neon_rosa"],
    COLORS["neon_morado"],
    COLORS["neon_azul"],
    COLORS["neon_verde"],
    COLORS["neon_amarillo"],
    COLORS["neon_naranja"]
]

# Parámetros del círculo
CIRCULO = {
    "radio": int(SCREEN_HEIGHT * 0.23),
    "grosor": 10,
    "vel_rotacion": 0.7,
    "y_offset": 100,
    "apertura": 30,
    "color_shift_speed": 0.02  # Velocidad de cambio de color para efecto arcoíris
}

# Parámetros de la imagen del arco
ARCO = {
    "ancho": 80,
    "alto": 50,
    "offset": 22,
    "escala": 1.0,
    "rotacion_manual": 180
}

# Configuración de los equipos
LOGOS = {
    "local": {
        "nombre": "Atlético Madrid",
        "archivo": "AMadrid2.png",
        "tamaño_juego": (45, 60),
        "tamaño_marcador": (65, 80),
        "color_trazo": COLORS["neon_rosa"]  # Color de trazo para el equipo local
    },
    "visitante": {
        "nombre": "Barcelona",
        "archivo": "Barcelona1.png",
        "tamaño_juego": (60, 60),
        "tamaño_marcador": (80, 80),
        "color_trazo": COLORS["neon_azul"]  # Color de trazo para el equipo visitante
    }
}

# Configuración física
VELOCIDAD_BASE = 1.5
AMORTIGUACION = 0.99

# Configuración de efectos
EFECTO_TRAZO = {
    "longitud": 15,  # Número de posiciones a recordar para el trazo
    "fade_rate": 10  # Velocidad de desvanecimiento del trazo (mayor = más rápido)
}

# Configuración de animación de gol
ANIMACION_GOL = {
    "duracion": 120,  # Duración de la animación en frames
    "num_ondas": 4,   # Número de ondas a generar
    "velocidad": 3,   # Velocidad de expansión de las ondas
    "grosor": 5       # Grosor de las ondas
}

# Duración del partido en segundos (90 minutos)
DURACION_PARTIDO = 90

# Centros y posiciones
centro_circulo = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + CIRCULO["y_offset"])

class Balon:
    def __init__(self, equipo_data):
        self.equipo = equipo_data["nombre"]
        self.archivo_logo = equipo_data["archivo"]
        self.tamaño_juego = equipo_data["tamaño_juego"]
        self.tamaño_marcador = equipo_data["tamaño_marcador"]
        self.color_trazo = equipo_data["color_trazo"]
        
        # Cargar los logos con los tamaños personalizados
        self.logo = self.cargar_logo(self.archivo_logo, self.tamaño_juego)
        self.logo_marcador = self.cargar_logo(self.archivo_logo, self.tamaño_marcador)
        
        # Usar el ancho del logo para determinar el radio de colisión
        self.radio = self.logo.get_width() // 2
        self.reset_posicion()
        self.puntos = 0
        self.animacion_gol = False
        self.tiempo_animacion = 0
        self.escala_animacion = 1.0
        
        # Para efecto de trazo
        self.posiciones_previas = deque(maxlen=EFECTO_TRAZO["longitud"])
        self.colores_trazo = [self.color_trazo]  # Iniciar con el color base del equipo
        self.ciclo_color = 0  # Para efectos arcoíris en el trazo
        
    def cargar_logo(self, archivo, tamano):
        try:
            imagen = pygame.image.load(os.path.join("logos", archivo)).convert_alpha()
            return pygame.transform.smoothscale(imagen, tamano)
        except Exception as e:
            print(f"Error cargando logo {archivo}: {e}")
            # Crear una superficie fallback en caso de error
            fallback = pygame.Surface(tamano, pygame.SRCALPHA)
            pygame.draw.circle(fallback, self.color_trazo, (tamano[0]//2, tamano[1]//2), min(tamano)//2)
            return fallback
            
    def reset_posicion(self):
        angulo = random.uniform(0, 2 * math.pi)
        distancia = random.uniform(0, CIRCULO["radio"] * 0.7)
        self.x = centro_circulo[0] + distancia * math.cos(angulo)
        self.y = centro_circulo[1] + distancia * math.sin(angulo)
        
        angulo_vel = random.uniform(0, 2 * math.pi)
        self.dx = VELOCIDAD_BASE * math.cos(angulo_vel)
        self.dy = VELOCIDAD_BASE * math.sin(angulo_vel)
        
        # Limpiar trazo al reiniciar posición
        self.posiciones_previas.clear()
    
    def actualizar_trazo(self):
        # Actualizar colores del trazo para efecto arcoíris
        self.ciclo_color = (self.ciclo_color + 0.05) % len(NEON_COLORS)
        indice_actual = int(self.ciclo_color)
        indice_siguiente = (indice_actual + 1) % len(NEON_COLORS)
        factor = self.ciclo_color - indice_actual
        
        # Interpolar entre colores para transición suave
        color_actual = NEON_COLORS[indice_actual]
        color_siguiente = NEON_COLORS[indice_siguiente]
        
        r = int(color_actual[0] * (1 - factor) + color_siguiente[0] * factor)
        g = int(color_actual[1] * (1 - factor) + color_siguiente[1] * factor)
        b = int(color_actual[2] * (1 - factor) + color_siguiente[2] * factor)
        
        self.colores_trazo = [(r, g, b)]
        
        # Guardar posición actual para el trazo
        self.posiciones_previas.append((int(self.x), int(self.y)))
    
    def actualizar(self, otro_balon, juego):
        # Actualizar animación de gol si está activa
        if self.animacion_gol:
            self.tiempo_animacion += 1
            self.escala_animacion = 1.0 + math.sin(self.tiempo_animacion * 0.2) * 0.3
            
            # Terminar animación después de un tiempo
            if self.tiempo_animacion > 30:
                self.animacion_gol = False
                self.tiempo_animacion = 0
                self.escala_animacion = 1.0
        else:
            self.x += self.dx
            self.y += self.dy
            self.actualizar_trazo()  # Actualizar trazo antes de aplicar colisiones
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
            
            # Verificar si el balón salió por la apertura (arco)
            if abs(angulo_relativo - 190) < CIRCULO["apertura"] / 2:
                self.puntos += 1
                # Activar animación de gol
                self.animacion_gol = True
                self.tiempo_animacion = 0
                # Cambiar dirección de giro
                juego.vel_rotacion *= -1
                # Activar animación de ondas al marcar gol
                juego.iniciar_animacion_gol()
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
            # Obtener ángulo relativo para verificar si estamos en la apertura
            angulo = math.atan2(dy, dx)
            angulo_grados = math.degrees(angulo)
            angulo_relativo = (angulo_grados - juego.rotacion + 360) % 360
            
            # Si no estamos en la apertura, mantener dentro del círculo
            if abs(angulo_relativo - 180) >= CIRCULO["apertura"] / 2:
                self.x = centro_circulo[0] + (CIRCULO["radio"] - self.radio) * math.cos(angulo)
                self.y = centro_circulo[1] + (CIRCULO["radio"] - self.radio) * math.sin(angulo)
                
                normal = (dx / distancia, dy / distancia)
                dot = self.dx * normal[0] + self.dy * normal[1]
                self.dx = (self.dx - 2 * dot * normal[0]) * AMORTIGUACION
                self.dy = (self.dy - 2 * dot * normal[1]) * AMORTIGUACION
    
    def dibujar_trazo(self):
        if len(self.posiciones_previas) <= 1:
            return
        
        # Dibujar trazo con efecto de desvanecimiento
        for i in range(len(self.posiciones_previas) - 1):
            pos1 = self.posiciones_previas[i]
            pos2 = self.posiciones_previas[i+1]
            
            # Calcular opacidad basada en la posición en la lista (más reciente = más opaco)
            opacidad = int(255 * (i / len(self.posiciones_previas)))
            
            # Obtener color base de la lista de colores
            color_base = self.colores_trazo[0]
            color = (*color_base, opacidad)
            
            # Calcular grosor basado en la posición (más reciente = más grueso)
            grosor = int(3 * (i / len(self.posiciones_previas)) + 1)
            
            # Dibujar segmento del trazo
            pygame.draw.line(screen, color, pos1, pos2, grosor)
    
    def dibujar(self):
        # Dibujar trazo primero (detrás del logo)
        self.dibujar_trazo()
        
        if self.animacion_gol:
            # Dibujar animación de gol con resplandor neón
            escala_ancho = int(self.logo.get_width() * self.escala_animacion)
            escala_alto = int(self.logo.get_height() * self.escala_animacion)
            logo_escalado = pygame.transform.smoothscale(self.logo, (escala_ancho, escala_alto))
            
            # Crear un resplandor neón pulsante
            resplandor_size = max(escala_ancho, escala_alto) + 20
            resplandor = pygame.Surface((resplandor_size*2, resplandor_size*2), pygame.SRCALPHA)
            
            # Pulsar entre colores neón
            indice_color = int((pygame.time.get_ticks() / 100) % len(NEON_COLORS))
            color_resplandor = NEON_COLORS[indice_color]
            
            # Dibujar múltiples círculos para efecto de resplandor
            for radio in range(resplandor_size, 0, -5):
                opacidad = int(150 * (radio / resplandor_size))
                pygame.draw.circle(resplandor, (*color_resplandor, opacidad), 
                                  (resplandor_size, resplandor_size), radio)
            
            # Dibujar resplandor y logo
            screen.blit(resplandor, (int(self.x) - resplandor_size, int(self.y) - resplandor_size))
            screen.blit(logo_escalado, (int(self.x) - logo_escalado.get_width()//2, int(self.y) - logo_escalado.get_height()//2))
        else:
            screen.blit(self.logo, (int(self.x) - self.radio, int(self.y) - self.radio))

class Onda:
    def __init__(self, centro, color_inicial, radio_inicial=0):
        self.centro = centro
        self.radio = radio_inicial
        self.color_base = color_inicial
        self.opacidad = 255
        self.activa = True
        
    def actualizar(self):
        self.radio += ANIMACION_GOL["velocidad"]
        self.opacidad -= 255 / (CIRCULO["radio"] * 1.5 / ANIMACION_GOL["velocidad"])
        
        if self.opacidad <= 0 or self.radio > CIRCULO["radio"] * 1.5:
            self.activa = False
            
    def dibujar(self):
        if not self.activa:
            return
            
        color = (*self.color_base, int(self.opacidad))
        pygame.draw.circle(screen, color, self.centro, self.radio, ANIMACION_GOL["grosor"])

class Juego:
    def __init__(self):
        self.rotacion = 0
        self.vel_rotacion = CIRCULO["vel_rotacion"]
        self.cargar_elementos()
        self.iniciar_partido()
        self.fuente_equipo = pygame.font.SysFont("Arial", 22, bold=True)
        self.partido_finalizado = False
        self.tiempo_arcoiris = 0
        
        # Efectos de animación
        self.ondas = []
        self.tiempo_animacion_gol = 0
        self.animacion_gol_activa = False
        
    def cargar_elementos(self):
        try:
            # Cargar el logo de la UEFA
            self.logo_uefa = pygame.image.load(os.path.join("assets", "Laliga.png")).convert_alpha()
            self.logo_uefa = pygame.transform.smoothscale(self.logo_uefa, (50, 50))
            
            # Cargar la imagen del arco
            self.imagen_arco = pygame.image.load(os.path.join("assets", "arco3.png")).convert_alpha()
            
            # Ajustar el tamaño de la imagen
            ancho_final = int(ARCO["ancho"] * ARCO["escala"])
            alto_final = int(ARCO["alto"] * ARCO["escala"])
            self.imagen_arco = pygame.transform.smoothscale(self.imagen_arco, (ancho_final, alto_final))
            
            # Mejorar imagen del arco con efecto neón
            self.aplicar_efecto_neon_a_imagen(self.imagen_arco)
            
        except Exception as e:
            print(f"Error cargando assets: {e}")
            # Crear una superficie fallback
            ancho_final = int(ARCO["ancho"] * ARCO["escala"])
            alto_final = int(ARCO["alto"] * ARCO["escala"])
            self.imagen_arco = pygame.Surface((ancho_final, alto_final), pygame.SRCALPHA)
            pygame.draw.rect(self.imagen_arco, COLORS["blanco"], (0, 0, ancho_final, alto_final), 2)
            
    def aplicar_efecto_neon_a_imagen(self, imagen):
        # Crear una copia para aplicar efectos
        pixels_array = pygame.surfarray.pixels3d(imagen)
        
        # Para cada pixel no transparente, hacer que brille más
        for x in range(imagen.get_width()):
            for y in range(imagen.get_height()):
                if imagen.get_at((x, y))[3] > 0:  # Si no es completamente transparente
                    r, g, b, _ = imagen.get_at((x, y))
                    # Aumentar brillo manteniendo el color
                    factor = 1.5
                    r = min(255, int(r * factor))
                    g = min(255, int(g * factor))
                    b = min(255, int(b * factor))
                    imagen.set_at((x, y), (r, g, b, 255))
        
    def iniciar_partido(self):
        # Usar los datos de configuración para crear los balones
        self.balon_local = Balon(LOGOS["local"])
        self.balon_visitante = Balon(LOGOS["visitante"])
    
    def iniciar_animacion_gol(self):
        self.animacion_gol_activa = True
        self.tiempo_animacion_gol = 0
        self.ondas.clear()
        
        # Crear la primera onda
        indice_color = random.randint(0, len(NEON_COLORS)-1)
        self.ondas.append(Onda(centro_circulo, NEON_COLORS[indice_color]))
    
    def actualizar_animacion_gol(self):
        if not self.animacion_gol_activa:
            return
            
        self.tiempo_animacion_gol += 1
        
        # Generar nuevas ondas periódicamente
        if self.tiempo_animacion_gol % (ANIMACION_GOL["duracion"] // ANIMACION_GOL["num_ondas"]) == 0:
            indice_color = (self.tiempo_animacion_gol // 10) % len(NEON_COLORS)
            self.ondas.append(Onda(centro_circulo, NEON_COLORS[indice_color]))
        
        # Actualizar todas las ondas
        for onda in self.ondas:
            onda.actualizar()
            
        # Eliminar ondas inactivas
        self.ondas = [onda for onda in self.ondas if onda.activa]
        
        # Finalizar animación
        if self.tiempo_animacion_gol >= ANIMACION_GOL["duracion"]:
            self.animacion_gol_activa = False
    
    def obtener_color_arcoiris(self):
        # Actualizar tiempo para cambio de color
        self.tiempo_arcoiris += CIRCULO["color_shift_speed"]
        
        # Calcular índice del color actual y siguiente
        indice_actual = int(self.tiempo_arcoiris) % len(NEON_COLORS)
        indice_siguiente = (indice_actual + 1) % len(NEON_COLORS)
        
        # Factor de interpolación entre colores (0.0 a 1.0)
        factor = self.tiempo_arcoiris - int(self.tiempo_arcoiris)
        
        # Interpolar entre colores para transición suave
        color1 = NEON_COLORS[indice_actual]
        color2 = NEON_COLORS[indice_siguiente]
        
        r = int(color1[0] * (1 - factor) + color2[0] * factor)
        g = int(color1[1] * (1 - factor) + color2[1] * factor)
        b = int(color1[2] * (1 - factor) + color2[2] * factor)
        
        return (r, g, b)
    
    def dibujar_circulo_neon(self):
        # Dibujar múltiples círculos para efecto de resplandor
        for offset in range(5, 0, -1):
            opacidad = 100 - offset * 15  # Menor opacidad en círculos exteriores
            color_rgb = self.obtener_color_arcoiris()
            color = (*color_rgb, max(0, opacidad))
            
            radio = CIRCULO["radio"] + offset * 2
            pygame.draw.circle(screen, color, centro_circulo, radio, 2)
        
        # Dibujar círculo principal con color arcoíris
        color_principal = self.obtener_color_arcoiris()
        pygame.draw.circle(screen, color_principal, centro_circulo, CIRCULO["radio"], CIRCULO["grosor"])
    
    def dibujar_interfaz(self, tiempo):
        # Fondo negro para resaltar efectos neón
        screen.fill(COLORS["fondo"])
        
        # Dibujar ondas primero (detrás de todo)
        for onda in self.ondas:
            onda.dibujar()
        
        # Dibujar círculo con efecto neón arcoíris
        self.dibujar_circulo_neon()
        
        # Dibujar apertura en el círculo (portería) usando la imagen
        angulo_central = math.radians(self.rotacion + 180)
        
        # Calcular la posición central del arco con offset ajustable
        radio_ajustado = CIRCULO["radio"] + ARCO["offset"]
        pos_x = centro_circulo[0] + radio_ajustado * math.cos(angulo_central)
        pos_y = centro_circulo[1] + radio_ajustado * math.sin(angulo_central)
        
        # Rotar la imagen del arco
        angulo_rotacion_total = -self.rotacion - 90 + ARCO["rotacion_manual"]
        imagen_rotada = pygame.transform.rotate(self.imagen_arco, angulo_rotacion_total)
        
        # Obtener el rectángulo de la imagen rotada
        rect_rotado = imagen_rotada.get_rect()
        rect_rotado.center = (pos_x, pos_y)
        
        # Dibujar la imagen rotada
        screen.blit(imagen_rotada, rect_rotado)
        
        # Balones
        self.balon_local.dibujar()
        self.balon_visitante.dibujar()
        
        # Marcador estilo profesional
        self.dibujar_marcador(tiempo)
        
    def dibujar_marcador(self, tiempo):
        # Calcular el tiempo restringido a 90 minutos
        tiempo_mostrado = min(tiempo, DURACION_PARTIDO)
        
        # Panel de fondo con efecto neón
        panel_width = 350
        panel_height = 140
        panel_x = SCREEN_WIDTH // 2 - panel_width // 2
        panel_y = 125
        
        # Dibujar panel con borde neón
        color_borde = self.obtener_color_arcoiris()
        
        # Dibujar rectángulo principal semitransparente
        panel = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        panel.fill((20, 20, 30, 200))  # Fondo oscuro semitransparente
        screen.blit(panel, (panel_x, panel_y))
        
        # Dibujar borde neón
        pygame.draw.rect(screen, color_borde, (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Logo UEFA (pequeño encima del marcador) con resplandor
        logo_uefa_y = panel_y - 20
        
        # Dibujar resplandor detrás del logo
        resplandor = pygame.Surface((70, 70), pygame.SRCALPHA)
        pygame.draw.circle(resplandor, (*color_borde, 150), (35, 35), 30)
        screen.blit(resplandor, (SCREEN_WIDTH // 2 - 35, logo_uefa_y - 10))
        
        # Dibujar logo
        screen.blit(self.logo_uefa, (SCREEN_WIDTH // 2 - self.logo_uefa.get_width() // 2, logo_uefa_y))
        
        # Marcador central con estilo neón
        fuente_marcador = pygame.font.SysFont("Arial", 72, bold=True)
        marcador_texto = f"{self.balon_local.puntos}:{self.balon_visitante.puntos}"
        
        # Crear efecto de brillo neón para el texto
        for offset in range(3, 0, -1):
            # Color con diferente opacidad para cada capa
            color_text = (*color_borde, 100 + 50 * offset)
            txt_offset = fuente_marcador.render(marcador_texto, True, color_text)
            screen.blit(txt_offset, (SCREEN_WIDTH // 2 - txt_offset.get_width() // 2 + offset//2, 
                                    panel_y + 20 + offset//2))
        
        # Texto principal
        txt_marcador = fuente_marcador.render(marcador_texto, True, COLORS["blanco"])
        screen.blit(txt_marcador, (SCREEN_WIDTH // 2 - txt_marcador.get_width() // 2, panel_y + 20))
        
        # Tiempo con efecto neón
        fuente_tiempo = pygame.font.SysFont("Arial", 28, bold=True)
        tiempo_texto = f"{tiempo_mostrado}'"
        
        # Efecto de brillo para el tiempo
        txt_tiempo_glow = fuente_tiempo.render(tiempo_texto, True, color_borde)
        screen.blit(txt_tiempo_glow, (SCREEN_WIDTH // 2 - txt_tiempo_glow.get_width() // 2 + 1, panel_y + 91))
        
        # Texto principal del tiempo
        txt_tiempo = fuente_tiempo.render(tiempo_texto, True, COLORS["blanco"])
        screen.blit(txt_tiempo, (SCREEN_WIDTH // 2 - txt_tiempo.get_width() // 2, panel_y + 90))
        
        # Logos y nombres de equipos con efectos neón
        # Local - izquierda
        logo_local_x = panel_x + 20
        logo_local_y = panel_y + panel_height // 2 - self.balon_local.logo_marcador.get_height() // 2
        
        # Resplandor detrás del logo local
        resplandor_local = pygame.Surface((self.balon_local.logo_marcador.get_width() + 20, 
                                         self.balon_local.logo_marcador.get_height() + 20), pygame.SRCALPHA)
        pygame.draw.ellipse(resplandor_local, (*self.balon_local.color_trazo, 100), 
                           (0, 0, resplandor_local.get_width(), resplandor_local.get_height()))
        screen.blit(resplandor_local, (logo_local_x - 10, logo_local_y - 10))
        
        screen.blit(self.balon_local.logo_marcador, (logo_local_x, logo_local_y))
        
        # Texto del equipo local con efecto neón
        txt_local = self.fuente_equipo.render(self.balon_local.equipo, True, self.balon_local.color_trazo)
        txt_local_x = logo_local_x + self.balon_local.logo_marcador.get_width() // 2 - txt_local.get_width() // 2
        screen.blit(txt_local,
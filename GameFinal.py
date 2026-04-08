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
pygame.display.set_caption("Copa del Rey")

# Configuración de rendimiento
clock = pygame.time.Clock()
FPS = 120

# Paleta de colores - AQUÍ PUEDES CAMBIAR EL COLOR DE FONDO Y OTROS COLORES
COLORS = {
    "fondo": (246, 54, 54),  # Color de fondo (RGB) - Cámbialo aquí
    "blanco": (255, 255, 255),
    "rojo": (200, 30, 30),
    "azul": (30, 30, 200),
    "gris": (100, 100, 100),  # Nuevo color para el marcador
    "amarillo": (255, 255, 0),  # Color para la animación de gol
}

# Parámetros del círculo - AQUÍ PUEDES AJUSTAR EL TAMAÑO Y GROSOR DEL CÍRCULO
CIRCULO = {
    "radio": int(SCREEN_HEIGHT * 0.23),  # Tamaño del círculo - Modifica el 0.28 para hacerlo más grande/pequeño
    "grosor": 10,  # Grosor de la línea del círculo
    "vel_rotacion": 0.7,  # Velocidad de rotación del arco - Aumenta/disminuye este valor
    "y_offset": 100,  # Desplazamiento vertical del círculo
    "apertura": 35  # Apertura del arco en grados
}

# PARÁMETROS DE LA IMAGEN DEL ARCO - AJUSTA ESTOS VALORES MANUALMENTE
ARCO = {
    "ancho": 80,    # Ancho de la imagen del arco en píxeles
    "alto": 50,     # Alto de la imagen del arco en píxeles
    "offset": 22,    # Offset de la imagen del arco respecto al borde del círculo (positivo = hacia afuera, negativo = hacia adentro)
    "escala": 1.0,   # Factor de escala adicional para la imagen (1.0 = tamaño original)
    "rotacion_manual": 180   # Rotación manual adicional en grados (0-360) - NUEVO PARÁMETRO
}

# NUEVO: Configuración individual para los logos de los equipos
# Puedes ajustar estos valores según tus preferencias
LOGOS = {
    "local": {
        "nombre": "FC Barcelona",
        "archivo": "Barcelona1.png",
        "tamaño_juego": (50, 50),    # Tamaño del logo en el campo de juego (ancho, alto)
        "tamaño_marcador": (80, 80)  # Tamaño del logo en el marcador (ancho, alto)
    },
    "visitante": {
        "nombre": "Real Madrid",
        "archivo": "RMadrid.png",
        "tamaño_juego": (60, 60),    # Tamaño del logo en el campo de juego (ancho, alto)
        "tamaño_marcador": (80, 80)  # Tamaño del logo en el marcador (ancho, alto)
    }
}

# Configuración física - AQUÍ PUEDES CAMBIAR LA VELOCIDAD DE LAS BOLAS
VELOCIDAD_BASE = 1.3  # Velocidad de las bolas - Aumenta/disminuye este valor
AMORTIGUACION = 1.0  # Factor de amortiguación en colisiones (0.0 a 1.0)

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
        
    def cargar_logo(self, archivo, tamano):
        try:
            imagen = pygame.image.load(os.path.join("logos", archivo)).convert_alpha()
            return pygame.transform.smoothscale(imagen, tamano)
        except Exception as e:
            print(f"Error cargando logo {archivo}: {e}")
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
    
    def dibujar(self):
        if self.animacion_gol:
            # Dibujar animación de gol
            escala_ancho = int(self.logo.get_width() * self.escala_animacion)
            escala_alto = int(self.logo.get_height() * self.escala_animacion)
            logo_escalado = pygame.transform.smoothscale(self.logo, (escala_ancho, escala_alto))
            
            # Crear un resplandor amarillo
            resplandor = pygame.Surface((escala_ancho + 20, escala_alto + 20), pygame.SRCALPHA)
            pygame.draw.circle(resplandor, (*COLORS["amarillo"], 150), 
                              (resplandor.get_width()//2, resplandor.get_height()//2), 
                              max(escala_ancho, escala_alto)//2 + 10)
            
            # Dibujar resplandor y logo
            screen.blit(resplandor, (int(self.x) - resplandor.get_width()//2, int(self.y) - resplandor.get_height()//2))
            screen.blit(logo_escalado, (int(self.x) - logo_escalado.get_width()//2, int(self.y) - logo_escalado.get_height()//2))
        else:
            screen.blit(self.logo, (int(self.x) - self.radio, int(self.y) - self.radio))

class Juego:
    def __init__(self):
        self.rotacion = 0
        self.vel_rotacion = CIRCULO["vel_rotacion"]  # Usar variable separada para la velocidad de rotación
        self.cargar_elementos()
        self.iniciar_partido()
        self.fuente_equipo = pygame.font.SysFont("Arial", 22, bold=True)
        self.partido_finalizado = False
        
    def cargar_elementos(self):
        try:
            # Cargar el logo de la UEFA
            self.logo_uefa = pygame.image.load(os.path.join("assets", "Rey.png")).convert_alpha()
            # AQUÍ PUEDES CAMBIAR EL TAMAÑO DEL LOGO DE UEFA
            self.logo_uefa = pygame.transform.smoothscale(self.logo_uefa, (60, 60))
            
            # Cargar la imagen del arco
            self.imagen_arco = pygame.image.load(os.path.join("assets", "arco3.png")).convert_alpha()
            
            # Ajustar el tamaño de la imagen usando los parámetros definidos en ARCO
            ancho_final = int(ARCO["ancho"] * ARCO["escala"])
            alto_final = int(ARCO["alto"] * ARCO["escala"])
            self.imagen_arco = pygame.transform.smoothscale(self.imagen_arco, (ancho_final, alto_final))
            
        except Exception as e:
            print(f"Error cargando assets: {e}")
            sys.exit()
        
    def iniciar_partido(self):
        # Usar los datos de configuración para crear los balones
        self.balon_local = Balon(LOGOS["local"])
        self.balon_visitante = Balon(LOGOS["visitante"])
    
    def dibujar_interfaz(self, tiempo):
        # AQUÍ SE APLICA EL COLOR DE FONDO
        screen.fill(COLORS["fondo"])
        
        # Círculo principal
        pygame.draw.circle(screen, COLORS["blanco"], centro_circulo, CIRCULO["radio"], CIRCULO["grosor"])
        
        # Dibujar apertura en el círculo (portería) usando la imagen
        angulo_central = math.radians(self.rotacion + 180)
        
        # Calcular la posición central del arco con offset ajustable
        radio_ajustado = CIRCULO["radio"] + ARCO["offset"]  # Aplicar offset al radio
        pos_x = centro_circulo[0] + radio_ajustado * math.cos(angulo_central)
        pos_y = centro_circulo[1] + radio_ajustado * math.sin(angulo_central)
        
        # Rotar la imagen del arco
        # Girar 90 grados adicionales porque la imagen está en horizontal
        # Aplicar la rotación manual adicional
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
        
        # Panel de fondo gris - AQUÍ PUEDES AJUSTAR LA POSICIÓN DEL MARCADOR
        panel_width = 350
        panel_height = 140
        panel_x = SCREEN_WIDTH // 2 - panel_width // 2
        panel_y = 125  # Posición vertical del marcador - AUMENTA ESTE VALOR PARA BAJARLO MÁS
        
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
        txt_local = self.fuente_equipo.render(self.balon_local.equipo, True, COLORS["blanco"])
        txt_local_x = logo_local_x + self.balon_local.logo_marcador.get_width() // 2 - txt_local.get_width() // 2
        screen.blit(txt_local, (txt_local_x, panel_y + panel_height - 30))
        
        # Visitante - derecha
        logo_visitante_x = panel_x + panel_width - 20 - self.balon_visitante.logo_marcador.get_width()
        logo_visitante_y = panel_y + panel_height // 2 - self.balon_visitante.logo_marcador.get_height() // 2
        screen.blit(self.balon_visitante.logo_marcador, (logo_visitante_x, logo_visitante_y))
        
        # Texto del equipo visitante
        txt_visitante = self.fuente_equipo.render(self.balon_visitante.equipo, True, COLORS["blanco"])
        txt_visitante_x = logo_visitante_x + self.balon_visitante.logo_marcador.get_width() // 2 - txt_visitante.get_width() // 2
        screen.blit(txt_visitante, (txt_visitante_x, panel_y + panel_height - 30))
        
        # Mostrar mensaje de gol reciente
        if self.balon_local.animacion_gol or self.balon_visitante.animacion_gol:
            equipo_gol = f"¡GOL DE {self.balon_local.equipo}!" if self.balon_local.animacion_gol else f"¡GOL DE {self.balon_visitante.equipo}!"
            fuente_gol = pygame.font.SysFont("Arial", 48, bold=True)
            txt_gol = fuente_gol.render(equipo_gol, True, COLORS["amarillo"])
            
            # Posición que se mueve ligeramente con la animación
            offset_y = math.sin(pygame.time.get_ticks() * 0.01) * 5
            
            screen.blit(txt_gol, (SCREEN_WIDTH // 2 - txt_gol.get_width() // 2, 
                                 SCREEN_HEIGHT // 2 - txt_gol.get_height() // 2 + offset_y))
        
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
            
        # Actualizar rotación usando la velocidad de rotación que puede cambiar
        self.rotacion = (self.rotacion - self.vel_rotacion) % 360
        self.balon_local.actualizar(self.balon_visitante, self)
        self.balon_visitante.actualizar(self.balon_local, self)

# Inicialización
juego = Juego()
tiempo_inicio = pygame.time.get_ticks()
ejecutando = True

# Controles para cambiar la rotación manual del arco
# Teclas R y T para aumentar/disminuir la rotación manual
def manejar_teclas():
    global ARCO, LOGOS
    teclas = pygame.key.get_pressed()
    
    # Modificar la rotación manual con las teclas R y T
    if teclas[pygame.K_r]:
        ARCO["rotacion_manual"] = (ARCO["rotacion_manual"] + 5) % 360  # Aumentar rotación en sentido horario
    elif teclas[pygame.K_t]:
        ARCO["rotacion_manual"] = (ARCO["rotacion_manual"] - 5) % 360  # Disminuir rotación en sentido antihorario

while ejecutando:
    delta_tiempo = clock.tick(FPS)
    tiempo_actual = (pygame.time.get_ticks() - tiempo_inicio) // 1000
    
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                ejecutando = False
    
    # Manejar la rotación manual con las teclas
    manejar_teclas()
    
    juego.actualizar(tiempo_actual)
    juego.dibujar_interfaz(tiempo_actual)
    pygame.display.flip()

pygame.quit()
sys.exit()
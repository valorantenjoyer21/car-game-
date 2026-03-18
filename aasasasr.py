import pygame as pg
import random

# --- CONFIGURACIÓN ---
pg.init()
ALTO, ANCHO = 800, 600
SCREEN = pg.display.set_mode((ANCHO, ALTO))
pg.display.set_caption("Triple Lane Racer")

# Colores y Constantes
WHITE, BLACK, GRAY, YELLOW, GOLD = (255, 255, 255), (20, 20, 20), (50, 50, 50), (255, 255, 0), (255, 215, 0)
RED, BLUE = (255, 50, 50), (50, 100, 255)

# Definición de Carriles (Centro de cada tercio de la pantalla)
CARRILES = [ANCHO // 6, ANCHO // 2, 5 * ANCHO // 6]
CLOCK = pg.time.Clock()
FONT = pg.font.SysFont("Consolas", 30, bold=True)

# --- CARGA DE RECURSOS ---
def load_img(name, w, h, fallback_color):
    try:
        img = pg.image.load(name).convert_alpha()
        return pg.transform.scale(img, (w, h))
    except:
        surf = pg.Surface((w, h))
        surf.fill(fallback_color)
        return surf

IMG_CAR1 = load_img("carro1.png", 60, 100, RED)
IMG_CAR2 = load_img("carro2.png", 60, 100, BLUE)
IMG_COIN = load_img("moneda.png", 40, 40, GOLD)

# --- CLASES ---
class GameObject:
    def __init__(self, img, x, y, speed):
        self.img = img
        self.rect = self.img.get_rect(center=(x, y))
        self.speed = speed

    def move(self):
        self.rect.y += self.speed

def draw_road():
    SCREEN.fill(GRAY)
    # Dibujar líneas divisorias de carriles
    pg.draw.line(SCREEN, WHITE, (ANCHO//3, 0), (ANCHO//3, ALTO), 5)
    pg.draw.line(SCREEN, WHITE, (2*ANCHO//3, 0), (2*ANCHO//3, ALTO), 5)
    # Líneas laterales
    pg.draw.line(SCREEN, YELLOW, (10, 0), (10, ALTO), 10)
    pg.draw.line(SCREEN, YELLOW, (ANCHO-10, 0), (ANCHO-10, ALTO), 10)

def menu():
    while True:
        SCREEN.fill(BLACK)
        txt = FONT.render("ELIGE TU COCHE: [1] ROJO o [2] AZUL", True, WHITE)
        SCREEN.blit(txt, (ANCHO//2 - txt.get_width()//2, ALTO//2))
        pg.display.flip()
        for event in pg.event.get():
            if event.type == pg.QUIT: pg.quit(); exit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_1: return IMG_CAR1
                if event.key == pg.K_2: return IMG_CAR2

def game_loop(player_img):
    current_lane = 1  # Empieza en el carril central
    player_rect = player_img.get_rect(center=(CARRILES[current_lane], ALTO - 100))
    
    obstacles = []
    coins = []
    score = 0
    collected = 0
    base_speed = 6
    
    running = True
    while running:
        draw_road()
        
        # Eventos de movimiento (cambio de carril con un toque)
        for event in pg.event.get():
            if event.type == pg.QUIT: return False
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_LEFT and current_lane > 0:
                    current_lane -= 1
                if event.key == pg.K_RIGHT and current_lane < 2:
                    current_lane += 1
        
        # Suavizar movimiento del jugador hacia el carril seleccionado
        target_x = CARRILES[current_lane]
        player_rect.centerx += (target_x - player_rect.centerx) * 0.2

        # Generación Ordenada (Cada 60 frames aprox)
        if random.randint(1, 40) == 1:
            lane = random.randint(0, 2)
            # Solo crear si no hay nada cerca en ese carril
            if not any(o.rect.y < 200 for o in obstacles + coins if o.rect.centerx == CARRILES[lane]):
                if random.random() > 0.3:
                    obstacles.append(GameObject(IMG_CAR1, CARRILES[lane], -100, base_speed))
                else:
                    coins.append(GameObject(IMG_COIN, CARRILES[lane], -100, base_speed - 1))

        # Actualizar Obstáculos
        for obs in obstacles[:]:
            obs.move()
            SCREEN.blit(obs.img, obs.rect)
            if obs.rect.colliderect(player_rect):
                running = False
            if obs.rect.top > ALTO:
                obstacles.remove(obs)
                score += 1
                base_speed += 0.05 # Aumento sutil

        # Actualizar Monedas
        for coin in coins[:]:
            coin.move()
            SCREEN.blit(coin.img, coin.rect)
            if coin.rect.colliderect(player_rect):
                collected += 1
                coins.remove(coin)
            elif coin.rect.top > ALTO:
                coins.remove(coin)

        # UI
        SCREEN.blit(player_img, player_rect)
        score_surf = FONT.render(f"PUNTOS: {score}  MONEDAS: {collected}", True, WHITE)
        SCREEN.blit(score_surf, (30, 20))
        
        pg.display.flip()
        CLOCK.tick(60)
    
    return True

# Iniciar Juego
while True:
    coche = menu()
    if not game_loop(coche): break

pg.quit()
import pygame
import sys
import random

# Configuración básica
WIDTH, HEIGHT = 600, 300 # Ajustado al tamaño del mapa
TILE_SIZE = 40
FPS = 60

# Colores
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)
GREY = (100, 100, 100)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
PINK = (255, 182, 193)

MAPA = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,2,2,0,0,0,0,0,2,2,0,0,1],
    [1,0,1,2,1,0,1,1,1,0,1,2,1,0,1],
    [1,2,2,2,2,2,2,3,2,2,2,2,2,2,1],
    [1,0,1,0,1,0,1,1,1,0,1,0,1,0,1],
    [1,0,0,2,2,0,0,0,0,0,2,2,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

class Entidad:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color

    def dibujar(self, screen):
        pygame.draw.circle(screen, self.color, (self.x * TILE_SIZE + 20, self.y * TILE_SIZE + 20), 15)
    
class Fantasma(Entidad):
    def __init__(self, x, y):
        super().__init__(x, y, PINK)
        self.move_delay = 30 
        self.timer = 0

    def mover(self):
        self.timer += 1 
        if self.timer >= self.move_delay:
            direcciones = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            random.shuffle(direcciones)
            for dx, dy in direcciones:
                nx, ny = self.x + dx, self.y + dy
                if 0 <= ny < len(MAPA) and 0 <= nx < len(MAPA[0]):
                    if MAPA[ny][nx] in [0, 3]: # Solo camina por suelo
                        self.x, self.y = nx, ny
                        break
            self.timer = 0

class Jugador(Entidad):
    def __init__(self, x, y):
        super().__init__(x, y, YELLOW)
        self.bombas = []
        self.vivo = True

    def mover(self, dx, dy):
        nx, ny = self.x + dx, self.y + dy
        if MAPA[ny][nx] not in [1, 2]: # No atraviesa paredes ni bloques
            self.x, self.y = nx, ny

class Bomba:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.timer = 90 
        self.explotando = False
        self.rango = 2

    def actualizar(self, fantasmas, jugador):
        self.timer -= 1 
        if self.timer == 0:
            self.explotando = True
            self.chequear_daño(fantasmas, jugador)
        return self.timer <= -10 # Se mantiene un poco para ver la explosión

    def chequear_daño(self, fantasmas, jugador):
        puntos = [(self.x, self.y)]
        for i in range(1, self.rango + 1):
            puntos.extend([(self.x+i, self.y), (self.x-i, self.y), (self.x, self.y+i), (self.x, self.y-i)])

        for px, py in puntos:
            # Daño a fantasmas
            for f in fantasmas[:]:
                if f.x == px and f.y == py:
                    fantasmas.remove(f)
            # Daño a jugador        
            if jugador.x == px and jugador.y == py:
                jugador.vivo = False
            # Romper bloques
            if 0 <= py < len(MAPA) and 0 <= px < len(MAPA[0]):
                if MAPA[py][px] == 2:
                    MAPA[py][px] = 3

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock() # Corregido

    pman = Jugador(1, 1)
    fantasmas = [Fantasma(13, 1), Fantasma(13, 5), Fantasma(1, 5)]

    while pman.vivo:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN: # Corregido: event.key
                if event.key == pygame.K_UP: pman.mover(0, -1)
                elif event.key == pygame.K_DOWN: pman.mover(0, 1)
                elif event.key == pygame.K_LEFT: pman.mover(-1, 0)
                elif event.key == pygame.K_RIGHT: pman.mover(1, 0)
                elif event.key == pygame.K_SPACE:
                    if len(pman.bombas) < 2: pman.bombas.append(Bomba(pman.x, pman.y))    

        for f in fantasmas:
            f.mover()
            if f.x == pman.x and f.y == pman.y:
                pman.vivo = False

        for b in pman.bombas[:]:
            if b.actualizar(fantasmas, pman):
                pman.bombas.remove(b)

        screen.fill(BLACK)
        
        # Dibujar Mapa
        for r, fila in enumerate(MAPA):
            for c, tile in enumerate(fila):
                rect = (c*TILE_SIZE, r*TILE_SIZE, TILE_SIZE, TILE_SIZE)
                if tile == 1: pygame.draw.rect(screen, GREY, rect) # Pared fija
                elif tile == 2: pygame.draw.rect(screen, BLUE, rect) # Destruible
                elif tile == 3: pygame.draw.circle(screen, WHITE, (c*TILE_SIZE+20, r*TILE_SIZE+20), 4)

        # Dibujar Bombas
        for b in pman.bombas:
            color = RED if b.explotando else (150, 0, 0)
            pygame.draw.circle(screen, color, (b.x*TILE_SIZE+20, b.y*TILE_SIZE+20), 18)
        
        for f in fantasmas: f.dibujar(screen)
        pman.dibujar(screen)
            
        pygame.display.flip()
        clock.tick(FPS)

    print('GAME OVER')
    pygame.quit()

if __name__ == '__main__':
    main()
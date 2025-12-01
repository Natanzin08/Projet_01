import pygame
import random
import math
import sys

# Inicializa
pygame.init()

# Configurações
LARGURA, ALTURA = 800, 600
FPS = 60

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
AZUL = (0, 200, 255)
VERMELHO = (255, 60, 60)
VERDE = (0, 255, 120)
AMARELO = (255, 255, 80)

# Tela
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Eco Orbs")
clock = pygame.time.Clock()
fonte = pygame.font.SysFont("consolas", 28)
fonte_titulo = pygame.font.SysFont("consolas", 60, bold=True)

# Sons (opcional)
try:
    pygame.mixer.init()
    som_coleta = None
except:
    som_coleta = None

# Função de distância
def distancia(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

# Fundo espacial dinâmico
class Estrela:
    def __init__(self):
        self.x = random.randint(0, LARGURA)
        self.y = random.randint(0, ALTURA)
        self.vel = random.uniform(0.5, 2.5)
        self.raio = random.randint(1, 2)
        self.cor = (255, 255, 255)

    def mover(self):
        self.y += self.vel
        if self.y > ALTURA:
            self.y = 0
            self.x = random.randint(0, LARGURA)

    def desenhar(self):
        pygame.draw.circle(tela, self.cor, (int(self.x), int(self.y)), self.raio)

# Classes principais
class Particula:
    def __init__(self):
        self.x = LARGURA // 2
        self.y = ALTURA // 2
        self.vel = 6
        self.raio = 12
        self.cor = AZUL
        self.trilha = []
        self.vidas = 3
        self.max_vidas = 5

    def mover(self):
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_w] or teclas[pygame.K_UP]:
            self.y -= self.vel
        if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
            self.y += self.vel
        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            self.x -= self.vel
        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            self.x += self.vel

        self.x = max(self.raio, min(LARGURA - self.raio, self.x))
        self.y = max(self.raio, min(ALTURA - self.raio, self.y))

        self.trilha.append((self.x, self.y))
        if len(self.trilha) > 20:
            self.trilha.pop(0)

    def desenhar(self):
        for i, (tx, ty) in enumerate(self.trilha):
            alpha = i / len(self.trilha)
            cor_fade = (
                int(self.cor[0] * alpha),
                int(self.cor[1] * alpha),
                int(self.cor[2] * alpha),
            )
            pygame.draw.circle(tela, cor_fade, (int(tx), int(ty)), int(self.raio * alpha))
        pygame.draw.circle(tela, self.cor, (int(self.x), int(self.y)), self.raio)

class Orb:
    def __init__(self, tipo="luz", jogador=None):
        seguro = False
        while not seguro:
            self.x = random.randint(30, LARGURA - 30)
            self.y = random.randint(30, ALTURA - 30)
            if jogador:
                d = distancia(self.x, self.y, jogador.x, jogador.y)
                if d > 150:
                    seguro = True
            else:
                seguro = True

        self.raio = 10
        self.tipo = tipo
        self.cor = VERDE if tipo == "luz" else VERMELHO
        self.vx = random.choice([-2, -1, 1, 2])
        self.vy = random.choice([-2, -1, 1, 2])

    def mover(self):
        self.x += self.vx
        self.y += self.vy
        if self.x <= 10 or self.x >= LARGURA - 10:
            self.vx *= -1
        if self.y <= 10 or self.y >= ALTURA - 10:
            self.vy *= -1

    def desenhar(self):
        pygame.draw.circle(tela, self.cor, (int(self.x), int(self.y)), self.raio)

# Mensagem de game over
def mostrar_mensagem(texto, cor):
    tela.fill(PRETO)
    msg = fonte.render(texto, True, cor)
    instru = fonte.render("Pressione ESPAÇO para continuar", True, BRANCO)
    tela.blit(msg, (LARGURA // 2 - msg.get_width() // 2, ALTURA // 2 - 30))
    tela.blit(instru, (LARGURA // 2 - instru.get_width() // 2, ALTURA // 2 + 20))
    pygame.display.flip()
    esperar_reinicio()

def esperar_reinicio():
    esperando = True
    while esperando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_SPACE:
                esperando = False
        pygame.time.wait(100)

# ===========================
# FUNÇÃO PRINCIPAL DO JOGO
# ===========================
def jogo():
    jogador = Particula()
    orbes = [Orb("luz", jogador) for _ in range(5)]
    inimigos = [Orb("sombra", jogador) for _ in range(3)]
    estrelas = [Estrela() for _ in range(80)]
    pontuacao = 0
    fase = 1
    rodando = True

    while rodando:
        clock.tick(FPS)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        jogador.mover()
        for orb in orbes + inimigos:
            orb.mover()

        for estrela in estrelas:
            estrela.mover()

        # Colisões
        for orb in orbes[:]:
            if distancia(jogador.x, jogador.y, orb.x, orb.y) < jogador.raio + orb.raio:
                orbes.remove(orb)
                pontuacao += 10
                jogador.vidas = min(jogador.vidas + 1, jogador.max_vidas)
                if som_coleta:
                    som_coleta.play()

        for inimigo in inimigos[:]:
            if distancia(jogador.x, jogador.y, inimigo.x, inimigo.y) < jogador.raio + inimigo.raio:
                inimigos.remove(inimigo)
                jogador.vidas -= 1
                if jogador.vidas <= 0:
                    mostrar_mensagem("VOCÊ MORREU!", VERMELHO)
                    return

        # Fases
        if pontuacao >= 100 and fase == 1:
            fase = 2
            for _ in range(2):
                inimigos.append(Orb("sombra", jogador))
            mostrar_mensagem("Você passou da primeira fase!", VERDE)

        if pontuacao >= 150 and fase == 2:
            fase = 3
            for _ in range(2):
                inimigos.append(Orb("sombra", jogador))
            mostrar_mensagem("Você passou da segunda fase!", VERDE)

        if pontuacao >= 200 and fase == 3:
            fase = 4
            for _ in range(2):
                inimigos.append(Orb("sombra", jogador))
            mostrar_mensagem("Você passou da terceira fase!", VERDE)

        if pontuacao >= 250 and fase == 4:
            fase = 5
            for _ in range(2):
                inimigos.append(Orb("sombra", jogador))
            mostrar_mensagem("Você passou da quarta fase!", VERDE)

        if pontuacao >= 300 and fase == 5:
            fase = 6
            for _ in range(2):
                inimigos.append(Orb("sombra", jogador))
            mostrar_mensagem("Você passou da quinta fase!", VERDE)
            
        if pontuacao >= 350 and fase == 6:
            fase = 7
            for _ in range(2):
                inimigos.append(Orb("sombra", jogador))
            mostrar_mensagem("Você passou da quarta fase!", VERDE)

        if pontuacao >= 350 and fase == 7:
            fase = 8
            for _ in range(2):
                inimigos.append(Orb("sombra", jogador))
            mostrar_mensagem("Você venceu o jogo!", AZUL)
            return

        # Reposição
        if len(orbes) < 5:
            orbes.append(Orb("luz", jogador))
        if random.random() < 0.01 + (fase * 0.001):
            inimigos.append(Orb("sombra", jogador))

        # Desenho
        tela.fill(PRETO)
        for estrela in estrelas:
            estrela.desenhar()

        jogador.desenhar()
        for orb in orbes + inimigos:
            orb.desenhar()

        # HUD
        texto = fonte.render(f"Pontuação: {pontuacao}", True, BRANCO)
        vidas_texto = fonte.render(f"Vidas: {jogador.vidas}", True, AMARELO)
        fase_texto = fonte.render(f"Fase: {fase}", True, VERDE)
        tela.blit(texto, (10, 10))
        tela.blit(vidas_texto, (10, 40))
        tela.blit(fase_texto, (10, 70))

        pygame.display.flip()

# ===========================
# INTRODUÇÕES ANIMADAS
# ===========================
def intro_texto(texto, cor, tempo_exibicao=1000):
    tela.fill(PRETO)
    texto_render = fonte_titulo.render(texto, True, cor)
    alpha_surface = pygame.Surface((LARGURA, ALTURA))
    alpha_surface.fill(PRETO)

    # Fade in
    for alpha in range(255, -1, -5):
        tela.fill(PRETO)
        tela.blit(texto_render, (LARGURA // 2 - texto_render.get_width() // 2, ALTURA // 2 - 50))
        alpha_surface.set_alpha(alpha)
        tela.blit(alpha_surface, (0, 0))
        pygame.display.flip()
        pygame.time.delay(30)

    pygame.time.delay(tempo_exibicao)

    # Fade out
    for alpha in range(0, 255, 5):
        tela.fill(PRETO)
        tela.blit(texto_render, (LARGURA // 2 - texto_render.get_width() // 2, ALTURA // 2 - 50))
        alpha_surface.set_alpha(alpha)
        tela.blit(alpha_surface, (0, 0))
        pygame.display.flip()
        pygame.time.delay(20)

def introducoes():
    intro_texto("NNS", BRANCO, 800)
    pygame.time.delay(300)
    intro_texto("NextGames Studio", VERDE, 1000)

# ===========================
# TELA INICIAL ANIMADA
# ===========================
def menu():
    introducoes()  # <- voltaram as logos ✨
    estrelas = [Estrela() for _ in range(80)]
    titulo_y = ALTURA // 2 - 100
    direcao = 1
    tempo_piscar = 0

    while True:
        clock.tick(FPS)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_SPACE:
                jogo()

        for estrela in estrelas:
            estrela.mover()

        titulo_y += 0.3 * direcao
        if titulo_y < ALTURA // 2 - 110 or titulo_y > ALTURA // 2 - 90:
            direcao *= -1

        tela.fill(PRETO)
        for estrela in estrelas:
            estrela.desenhar()

        titulo = fonte_titulo.render("ECO ORBS", True, AZUL)
        tela.blit(titulo, (LARGURA // 2 - titulo.get_width() // 2, int(titulo_y)))

        tempo_piscar += 1
        if tempo_piscar % 60 < 30:
            instru = fonte.render("Pressione ESPAÇO para começar", True, VERDE)
            tela.blit(instru, (LARGURA // 2 - instru.get_width() // 2, ALTURA // 2 + 100))

        pygame.display.flip()

# ===========================
# EXECUÇÃO
# ===========================
if __name__ == "__main__":
    menu()


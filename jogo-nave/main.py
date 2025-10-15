import pygame
import sys
import random

pygame.init()

# ----- CONFIGURAÇÕES -----
LARGURA = 800
ALTURA = 600
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("🚀 Flappy Ship - Campanha")

# ----- CORES -----
BRANCO = (255, 255, 255)
VERMELHO = (255, 0, 0)
AMARELO = (255, 255, 0)

# ----- FONTES -----
fonte_grande = pygame.font.SysFont("Arial", 48, bold=True)
fonte_media = pygame.font.SysFont("Arial", 36, bold=True)
fonte_pequena = pygame.font.SysFont("Arial", 24)

# ----- IMAGENS -----
naves_imgs = []
asteroides_imgs = []
fundos_imgs = []

for i in range(1, 6):
    # Naves
    try:
        nave = pygame.image.load(f"nave{i}.png").convert_alpha()
        nave = pygame.transform.scale(nave, (60, 40))
        naves_imgs.append(nave)
    except:
        temp = pygame.Surface((60, 40), pygame.SRCALPHA)
        pygame.draw.polygon(temp, (0, 200, 255), [(0, 0), (60, 20), (0, 40)])
        naves_imgs.append(temp)

    # Asteroides
    try:
        ast = pygame.image.load(f"asteroide{i}.png").convert_alpha()
        ast = pygame.transform.scale(ast, (80, 80))
        asteroides_imgs.append(ast)
    except:
        temp = pygame.Surface((80, 80))
        temp.fill((180, 180, 180))
        asteroides_imgs.append(temp)

    # Fundos
    try:
        fundo = pygame.image.load(f"fundo{i}.png").convert()
        fundo = pygame.transform.scale(fundo, (LARGURA, ALTURA))
        fundos_imgs.append(fundo)
    except:
        temp = pygame.Surface((LARGURA, ALTURA))
        temp.fill((10 * i * 20 % 255, 10 * i * 40 % 255, 10 * i * 60 % 255))
        fundos_imgs.append(temp)

# Planeta (único)
try:
    planeta_img = pygame.image.load("planeta.png").convert_alpha()
    planeta_img = pygame.transform.scale(planeta_img, (100, 100))
except:
    planeta_img = pygame.Surface((100, 100), pygame.SRCALPHA)
    pygame.draw.circle(planeta_img, (0, 255, 0), (50, 50), 50)

# ----- CONFIGURAÇÕES DE FASE -----
FASES = [
    {"velocidade": 4, "obstaculos": 12},
    {"velocidade": 5, "obstaculos": 14},
    {"velocidade": 6, "obstaculos": 16},
    {"velocidade": 7, "obstaculos": 18},
    {"velocidade": 8, "obstaculos": 20},
]


# ----- CLASSES -----
class Asteroide:
    def __init__(self, x, y, img):
        self.x = x
        self.y = y
        self.vel_y = random.choice([-2, -1, 1, 2])
        self.img = img
        self.mask = pygame.mask.from_surface(self.img)

    def atualizar(self):
        self.y += self.vel_y
        if self.y <= 0 or self.y >= ALTURA - self.img.get_height():
            self.vel_y *= -1


class Planeta:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.img = planeta_img
        self.rect = self.img.get_rect(topleft=(self.x, self.y))

    def atualizar(self, velocidade):
        self.x -= velocidade
        self.rect.topleft = (self.x, self.y)


# ----- FUNÇÕES AUXILIARES -----
def desenhar_texto(texto, fonte, cor, x, y, centralizar=True):
    img = fonte.render(texto, True, cor)
    rect = img.get_rect()
    if centralizar:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    TELA.blit(img, rect)


def gerar_obstaculos(qtd, img):
    obstaculos = []
    pos_x = LARGURA
    for i in range(qtd):
        pos_x += random.randint(250, 400)
        pos_y = random.randint(50, ALTURA - 130)
        obstaculos.append(Asteroide(pos_x, pos_y, img))
    return obstaculos


def jogar_fase(num_fase):
    fase = FASES[num_fase - 1]
    velocidade = fase["velocidade"]
    qtd_obstaculos = fase["obstaculos"]

    nave_img = naves_imgs[num_fase - 1]
    obstaculo_img = asteroides_imgs[num_fase - 1]
    fundo_atual = fundos_imgs[num_fase - 1]

    nave_x = 100
    nave_y = ALTURA // 2
    vel_y = 0
    gravidade = 0.5
    forca_pulo = -8

    obstaculos = gerar_obstaculos(qtd_obstaculos, obstaculo_img)
    planeta_visivel = False
    planeta = None

    fim_jogo = False
    missao_completa = False
    relogio = pygame.time.Clock()

    nave_mask = pygame.mask.from_surface(nave_img)

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE and not fim_jogo:
                    vel_y = forca_pulo
                if evento.key == pygame.K_r and fim_jogo and not missao_completa:
                    return False
                if evento.key == pygame.K_RETURN and missao_completa:
                    return True

        if not fim_jogo:
            vel_y += gravidade
            nave_y += vel_y

            # Atualiza posição dos asteroides
            for ast in obstaculos:
                ast.x -= velocidade
                ast.atualizar()

            # Remove asteroides que saíram da tela
            obstaculos = [ast for ast in obstaculos if ast.x > -80]

            # Colisão com asteroides
            nave_rect = pygame.Rect(nave_x, nave_y, nave_img.get_width(), nave_img.get_height())
            for ast in obstaculos:
                offset = (int(ast.x - nave_x), int(ast.y - nave_y))
                if nave_mask.overlap(ast.mask, offset):
                    fim_jogo = True

            # Colisão com limites da tela
            if nave_y < 0 or nave_y > ALTURA - nave_img.get_height():
                fim_jogo = True

            # Aparece planeta após últimos asteroides
            if len(obstaculos) == 0 and not planeta_visivel:
                planeta = Planeta(LARGURA + 50, random.randint(100, ALTURA - 150))
                planeta_visivel = True

            # Atualiza planeta
            if planeta_visivel:
                planeta.atualizar(velocidade)
                if nave_rect.colliderect(planeta.rect):
                    missao_completa = True
                    fim_jogo = True

        # --- DESENHO ---
        TELA.blit(fundo_atual, (0, 0))  # Fundo da fase

        # Desenha asteroides
        for ast in obstaculos:
            TELA.blit(ast.img, (ast.x, ast.y))

        # Desenha planeta
        if planeta_visivel:
            TELA.blit(planeta.img, (planeta.x, planeta.y))

        # Desenha nave
        TELA.blit(nave_img, (nave_x, nave_y))

        desenhar_texto(f"Fase {num_fase}", fonte_pequena, BRANCO, 70, 30, centralizar=False)

        # Mensagens de fim
        if fim_jogo:
            if missao_completa:
                desenhar_texto("🚀 Missão Concluída!", fonte_media, AMARELO, LARGURA // 2, ALTURA // 2 - 30)
                desenhar_texto("Pressione ENTER para próxima fase", fonte_pequena, BRANCO, LARGURA // 2,
                               ALTURA // 2 + 20)
            else:
                desenhar_texto("💥 Nave destruída!", fonte_media, VERMELHO, LARGURA // 2, ALTURA // 2 - 30)
                desenhar_texto("Pressione R para tentar novamente", fonte_pequena, BRANCO, LARGURA // 2,
                               ALTURA // 2 + 20)

        pygame.display.flip()
        relogio.tick(60)


def menu_principal():
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    return
                if evento.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        TELA.fill((10, 10, 30))
        desenhar_texto("🚀 FLAPPY SHIP", fonte_grande, AMARELO, LARGURA // 2, ALTURA // 2 - 100)
        desenhar_texto("Pressione ENTER para Jogar", fonte_media, BRANCO, LARGURA // 2, ALTURA // 2)
        desenhar_texto("Pressione ESC para Sair", fonte_pequena, (180, 180, 180), LARGURA // 2, ALTURA // 2 + 60)
        pygame.display.flip()


# ----- LOOP PRINCIPAL -----
while True:
    menu_principal()
    venceu_todas = True

    for fase in range(1, 6):
        venceu = jogar_fase(fase)
        if not venceu:
            venceu_todas = False
            break

    if venceu_todas:
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_RETURN:
                    break
            TELA.fill((10, 10, 30))
            desenhar_texto("🏁 PARABÉNS!", fonte_grande, AMARELO, LARGURA // 2, ALTURA // 2 - 60)
            desenhar_texto("Você completou todas as fases!", fonte_media, BRANCO, LARGURA // 2, ALTURA // 2)
            desenhar_texto("Pressione ENTER para voltar ao menu", fonte_pequena, (180, 180, 180), LARGURA // 2,
                           ALTURA // 2 + 60)
            pygame.display.flip()

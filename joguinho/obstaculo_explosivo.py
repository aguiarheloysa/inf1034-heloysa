from functools import lru_cache
from pathlib import Path

import pygame

from animacao_sprites import recortar_pose


TEMPO_PAVIO_MS = 550
DURACAO_EXPLOSAO_MS = 360
ALCANCE_ATIVACAO = 65
ALCANCE_LATERAL = 36
ALCANCE_VERTICAL = 46
PONTAS_EXPLOSAO = (
    (-1, 0.15), (-0.65, -0.08), (-0.85, -0.6), (-0.4, -0.45),
    (-0.3, -1), (0.05, -0.62), (0.4, -0.9), (0.5, -0.4),
    (0.88, -0.6), (0.78, -0.04), (1, 0.32), (0.5, 0.42),
    (0.55, 0.8), (0.05, 0.62), (-0.35, 0.85), (-0.4, 0.42),
)


def fundo_branco(r, g, b):
    return min(r, g, b) >= 225


@lru_cache(maxsize=2)
def carregar_imagem(arquivo, largura):
    caminho = Path(__file__).with_name("assets") / arquivo
    imagem = pygame.image.load(str(caminho)).convert_alpha()
    if arquivo.endswith(".jpg"):
        imagem = recortar_pose(imagem, imagem.get_rect(), fundo_branco)
    else:
        imagem = imagem.subsurface(imagem.get_bounding_rect())
    altura = round(imagem.get_height() * largura / imagem.get_width())
    return pygame.transform.smoothscale(imagem, (largura, altura))


class ObstaculoExplosivo:
    def __init__(self, arquivo, x, y_chao, largura):
        self.imagem = carregar_imagem(arquivo, largura)
        self.rect = self.imagem.get_rect(bottomleft=(x, y_chao))
        self.area_explosao = pygame.Rect(
            self.rect.left - ALCANCE_LATERAL,
            self.rect.top - ALCANCE_VERTICAL,
            self.rect.width + 2 * ALCANCE_LATERAL,
            self.rect.height + ALCANCE_VERTICAL,
        )
        self.area_ativacao = self.area_explosao.inflate(
            2 * (ALCANCE_ATIVACAO - ALCANCE_LATERAL), 0
        )
        self.tempo_pavio = None
        self.tempo_explosao = None

    @property
    def explodindo(self):
        return self.tempo_explosao is not None and self.tempo_explosao < DURACAO_EXPLOSAO_MS

    def atualizar(self, bruce, delta_ms):
        if self.tempo_explosao is not None:
            self.tempo_explosao = min(self.tempo_explosao + delta_ms, DURACAO_EXPLOSAO_MS)
            return
        if bruce.vida <= 0:
            return

        if self.tempo_pavio is None:
            if self.area_ativacao.colliderect(bruce.rect):
                self.tempo_pavio = TEMPO_PAVIO_MS
            return

        self.tempo_pavio -= delta_ms
        if self.tempo_pavio <= 0:
            self.tempo_explosao = 0
            if self.area_explosao.colliderect(bruce.rect):
                bruce.vida = 0

    def desenhar(self, tela):
        if self.explodindo:
            self.desenhar_explosao(tela)
        elif self.tempo_explosao is None:
            tela.blit(self.imagem, self.rect)
            if self.tempo_pavio is not None:
                cor = (255, 171, 65) if self.tempo_pavio // 85 % 2 else (230, 57, 44)
                pygame.draw.rect(tela, cor, self.area_explosao, 2, border_radius=6)

    def desenhar_explosao(self, tela):
        progresso = self.tempo_explosao / DURACAO_EXPLOSAO_MS
        expansao = min(1, 0.55 + progresso * 1.8)
        alfa = round(255 * (1 - progresso))
        efeito = pygame.Surface(self.area_explosao.size, pygame.SRCALPHA)
        centro_x, centro_y = efeito.get_rect().center
        for escala, cor in ((1, (255, 79, 27)), (0.72, (255, 166, 37)), (0.43, (255, 243, 160))):
            raio_x = (centro_x - 1) * expansao * escala
            raio_y = (centro_y - 1) * expansao * escala
            pontos = [(centro_x + raio_x * x, centro_y + raio_y * y) for x, y in PONTAS_EXPLOSAO]
            pygame.draw.polygon(efeito, (*cor, alfa), pontos)
        tela.blit(efeito, self.area_explosao)

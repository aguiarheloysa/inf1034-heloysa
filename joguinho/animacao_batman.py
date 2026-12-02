from functools import lru_cache
from pathlib import Path

import pygame

from animacao_bruce import fundo_quadriculado
from animacao_sprites import carregar_animacoes, recortar_pose


# Limites dos recortes na folha (esquerda, topo, direita, base).
PASSADAS = (
    (2, 10, 66, 100), (68, 10, 133, 100), (134, 10, 197, 100),
    (198, 10, 261, 100), (262, 10, 319, 100), (320, 10, 375, 100),
)
LIMITES_POSES = {
    "parado": (PASSADAS[0],),
    "andando": PASSADAS,
    "pulo": (
        (63, 116, 140, 222), (142, 145, 236, 222), (429, 101, 509, 222),
        (348, 121, 427, 222), (2, 320, 65, 396),
    ),
    "tiro": (
        (6, 935, 62, 1054), (150, 935, 216, 1054), (63, 935, 147, 1054),
        (150, 935, 216, 1054),
    ),
    "lâmina": (
        (86, 513, 156, 613), (157, 515, 233, 613), (235, 515, 328, 613),
        (329, 502, 412, 613),
    ),
}


def fundo_verde_claro(r, g, b):
    return g >= 85 and g - r >= 18 and g - b >= 13


@lru_cache(maxsize=1)
def carregar_animacoes_batman():
    regioes = {
        acao: [(x, y, fim - x, base - y) for x, y, fim, base in limites]
        for acao, limites in LIMITES_POSES.items()
    }
    animacoes = carregar_animacoes(
        "sprite-batman.jpg", regioes, fundo_verde_claro, (132, 98), direcao_original=1
    )
    # A corrida usa a mesma passada com uma cadência maior.
    animacoes["correndo"] = animacoes["andando"]
    return animacoes


@lru_cache(maxsize=1)
def carregar_lamina_batman():
    caminho = Path(__file__).with_name("assets") / "laminas-batman.png"
    imagem = pygame.image.load(str(caminho))
    lamina = recortar_pose(imagem, imagem.get_rect(), fundo_quadriculado)
    largura = 30
    altura = round(lamina.get_height() * largura / lamina.get_width())
    lamina = pygame.transform.smoothscale(lamina, (largura, altura))
    contorno = pygame.mask.from_surface(lamina).outline()
    pygame.draw.lines(lamina, (143, 182, 224), True, contorno)
    return lamina

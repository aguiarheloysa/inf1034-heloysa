from functools import lru_cache

from animacao_sprites import carregar_animacoes


# Recortes em (esquerda, topo, direita, base). Folha extraída por Ultimecia.
LIMITES_POSES = {
    "andando": (
        (64, 72, 99, 130), (99, 72, 139, 130),
        (198, 72, 240, 130), (240, 72, 280, 130),
    ),
    "correndo": (
        (280, 72, 322, 130), (322, 72, 374, 130),
        (374, 72, 421, 130), (421, 72, 461, 130),
        (99, 72, 139, 130), (139, 72, 198, 130),
        (198, 72, 240, 130), (240, 72, 280, 130),
    ),
    "tiro": (
        (87, 647, 129, 714), (129, 647, 174, 714),
        (174, 647, 224, 714), (418, 647, 463, 714),
    ),
    "faca": (
        (356, 135, 403, 206), (403, 135, 450, 206),
        (450, 135, 497, 206), (497, 135, 542, 206),
    ),
}


def fundo_verde(r, g, b):
    return g >= 65 and g - r >= 24 and abs(g - b) <= 26


@lru_cache(maxsize=1)
def carregar_animacoes_coringa():
    regioes = {
        acao: [(x, y, fim - x, base - y) for x, y, fim, base in limites]
        for acao, limites in LIMITES_POSES.items()
    }
    return carregar_animacoes(
        "sprite-coringa.jpg", regioes, fundo_verde, (96, 98), direcao_original=-1
    )

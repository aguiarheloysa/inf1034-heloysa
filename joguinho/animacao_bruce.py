from functools import lru_cache

from animacao_sprites import carregar_animacoes


# Cada linha tem cinco poses, com margens diferentes na folha original.
LINHAS = {
    "parado": (108, 329, (0, 144, 293, 441, 586, 736)),
    "andando": (360, 590, (0, 144, 293, 441, 586, 736)),
    "correndo": (625, 840, (0, 150, 290, 438, 579, 736)),
    "pulo": (849, 1171, (0, 151, 289, 433, 578, 736)),
}
TAMANHO_QUADRO = (45, 65)


def fundo_quadriculado(r, g, b):
    # O JPG guarda o quadriculado como pixels cinza e brancos.
    menor_canal = min(r, g, b)
    return menor_canal >= 125 and max(r, g, b) - menor_canal <= 28


@lru_cache(maxsize=1)
def carregar_animacoes_bruce():
    regioes = {
        acao: [(x, topo, fim - x, base - topo) for x, fim in zip(colunas, colunas[1:])]
        for acao, (topo, base, colunas) in LINHAS.items()
    }
    return carregar_animacoes(
        "sprite-bruce.jpg", regioes, fundo_quadriculado, TAMANHO_QUADRO, direcao_original=1
    )

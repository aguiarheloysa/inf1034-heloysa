from pathlib import Path

import pygame


TAMANHO_BLOCO = 25
CORES_TERRENO = {"=": (36, 42, 50), "#": (0, 0, 0)}
TIPOS_ITENS = {"A": "arma", "R": "armadura", "L": "lâminas"}
# B e C marcam Bruce e Coringa. T e O marcam lixeiras e ônibus.


class Mapa:
    def __init__(self, caminho):
        linhas = Path(caminho).read_text(encoding="utf-8").splitlines()
        if not linhas or not linhas[0] or any(len(linha) != len(linhas[0]) for linha in linhas):
            raise ValueError("O mapa deve ser uma matriz retangular.")

        self.matriz = [list(linha) for linha in linhas]
        self.tamanho = (len(self.matriz[0]) * TAMANHO_BLOCO, len(self.matriz) * TAMANHO_BLOCO)
        self.posicoes = {}
        self.terreno = []

        for linha, celulas in enumerate(self.matriz):
            for coluna, simbolo in enumerate(celulas):
                x = coluna * TAMANHO_BLOCO
                y = linha * TAMANHO_BLOCO
                if simbolo in CORES_TERRENO:
                    bloco = pygame.Rect(x, y, TAMANHO_BLOCO, TAMANHO_BLOCO)
                    self.terreno.append((bloco, CORES_TERRENO[simbolo]))
                elif simbolo != ".":
                    self.posicoes.setdefault(simbolo, []).append((x, y))

        self.blocos_solidos = tuple(bloco for bloco, _ in self.terreno)
        self.itens = [
            (tipo, x, y)
            for simbolo, tipo in TIPOS_ITENS.items()
            for x, y in self.posicoes.get(simbolo, ())
        ]

    def desenhar(self, tela):
        for bloco, cor in self.terreno:
            pygame.draw.rect(tela, cor, bloco)
            if cor == CORES_TERRENO["="]:
                pygame.draw.rect(tela, (22, 25, 31), bloco, 1)

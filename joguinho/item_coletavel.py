import math
from pathlib import Path

import pygame


RECURSOS_ITENS = {
    "arma": ("arma-batman.png", (255, 215, 0)),
    "armadura": ("armadura-batman.jpg", (255, 100, 100)),
    "lâminas": ("laminas-batman.png", (100, 200, 255)),
}


class ItemColetavel(pygame.sprite.Sprite):
    def __init__(self, x, y, tipo):
        super().__init__()
        nome_arquivo, cor = RECURSOS_ITENS[tipo]
        caminho_imagem = Path(__file__).with_name("assets") / nome_arquivo
        tamanho = (30, 30)

        try:
            imagem = pygame.image.load(str(caminho_imagem)).convert_alpha()
            self.image = pygame.transform.scale(imagem, tamanho)
        except (pygame.error, FileNotFoundError):
            self.image = pygame.Surface(tamanho)
            self.image.fill(cor)

        self.rect = self.image.get_rect(topleft=(x, y))
        self.tipo = tipo
        self.y_inicial = y
        self.tempo = 0

    def update(self):
        self.tempo += 0.1
        self.rect.y = self.y_inicial + math.sin(self.tempo) * 5

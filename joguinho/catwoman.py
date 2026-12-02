from pathlib import Path

import pygame


LARGURA_MOTO = 152
DURACAO_ENTRADA_MS = 1200
MARGEM_ESTACIONAR = 60


class Catwoman(pygame.sprite.Sprite):
    def __init__(self, largura_tela, y_chao, batman_x):
        super().__init__()
        caminho = Path(__file__).with_name("assets") / "catwoman-motorcycle.png"
        moto = pygame.image.load(str(caminho)).convert_alpha()
        moto = moto.subsurface(moto.get_bounding_rect())
        altura_moto = round(moto.get_height() * LARGURA_MOTO / moto.get_width())
        self.image = pygame.transform.smoothscale(moto, (LARGURA_MOTO, altura_moto))

        if batman_x < largura_tela // 2:
            self.image = pygame.transform.flip(self.image, True, False)
            self.x_inicio = largura_tela
            self.x_parada = largura_tela - LARGURA_MOTO - MARGEM_ESTACIONAR
        else:
            self.x_inicio = -LARGURA_MOTO
            self.x_parada = MARGEM_ESTACIONAR

        self.rect = self.image.get_rect(bottomleft=(self.x_inicio, y_chao))
        self.tempo_entrada = 0

    def update(self, delta_ms):
        self.tempo_entrada = min(self.tempo_entrada + delta_ms, DURACAO_ENTRADA_MS)
        restante = 1 - self.tempo_entrada / DURACAO_ENTRADA_MS
        self.rect.x = self.x_parada + round((self.x_inicio - self.x_parada) * restante ** 3)

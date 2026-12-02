import os

import pygame

from animacao_coringa import carregar_animacoes_coringa
from projetil import Projetil


INTERVALO_TIRO = 90
QUADROS_POR_POSE_ATAQUE = 6
PREPARO_ATAQUE = 2 * QUADROS_POR_POSE_ATAQUE
DISTANCIA_CORRIDA = 130
ALCANCE_PATRULHA = 100


class Coringa(pygame.sprite.Sprite):
    def __init__(self, x, y_chao, largura_tela=800):
        super().__init__()
        self.animacoes = carregar_animacoes_coringa()
        self.direcao = 1
        self.image = self.animacoes["andando"][self.direcao][0]
        self.rect = pygame.Rect(0, 0, 64, 84)
        self.rect.bottomleft = (x, y_chao)
        self.limites_patrulha = (
            max(0, x - ALCANCE_PATRULHA),
            min(largura_tela - self.rect.width, x + ALCANCE_PATRULHA),
        )

        assets = os.path.join(os.path.dirname(__file__), "assets")
        faca = pygame.image.load(os.path.join(assets, "faca-coringa.gif")).convert_alpha()
        faca = pygame.transform.rotate(faca, 55)
        faca = faca.subsurface(faca.get_bounding_rect())
        largura_faca = 32
        altura_faca = round(faca.get_height() * largura_faca / faca.get_width())
        faca = pygame.transform.smoothscale(faca, (largura_faca, altura_faca))
        self.imagens_faca = {-1: faca, 1: pygame.transform.flip(faca, True, False)}

        self.vida = 100
        self.tempo_movimento = 0
        self.tempo_tiro = 0
        self.tempo_ataque = None
        self.direcao_ataque = 1
        self.proxima_faca = True

    def update(self, grupo_projeteis_coringa, alvo_x):
        self.tempo_tiro += 1
        if self.tempo_ataque is None and self.tempo_tiro >= INTERVALO_TIRO - PREPARO_ATAQUE:
            self.tempo_ataque = 0

        if self.tempo_ataque is None:
            self.patrulhar(alvo_x)
        else:
            self.animar_ataque(grupo_projeteis_coringa, alvo_x)

    def patrulhar(self, alvo_x):
        perto = abs(alvo_x - self.rect.centerx) < DISTANCIA_CORRIDA
        velocidade = 4 if perto else 2
        acao = "correndo" if perto else "andando"
        quadros_por_pose = 5 if perto else 10
        limite_esquerdo, limite_direito = self.limites_patrulha

        self.rect.x += velocidade * self.direcao
        if self.rect.x <= limite_esquerdo or self.rect.x >= limite_direito:
            self.rect.x = min(limite_direito, max(limite_esquerdo, self.rect.x))
            self.direcao *= -1

        poses = self.animacoes[acao][self.direcao]
        self.image = poses[(self.tempo_movimento // quadros_por_pose) % len(poses)]
        self.tempo_movimento += 1

    def animar_ataque(self, grupo_projeteis_coringa, alvo_x):
        if self.tempo_ataque <= PREPARO_ATAQUE:
            self.direcao_ataque = 1 if alvo_x >= self.rect.centerx else -1

        acao = "faca" if self.proxima_faca else "tiro"
        poses = self.animacoes[acao][self.direcao_ataque]
        self.image = poses[self.tempo_ataque // QUADROS_POR_POSE_ATAQUE]

        if self.tempo_ataque == PREPARO_ATAQUE:
            self.atirar(grupo_projeteis_coringa, self.direcao_ataque)
            self.tempo_tiro = 0

        self.tempo_ataque += 1
        if self.tempo_ataque == len(poses) * QUADROS_POR_POSE_ATAQUE:
            self.tempo_ataque = None
            self.proxima_faca = not self.proxima_faca

    def atirar(self, grupo_projeteis_coringa, direcao):
        imagem = self.imagens_faca[direcao] if self.proxima_faca else None
        projetil = Projetil(0, 0, 7 * direcao, imagem=imagem)
        altura_lancamento = 66 if self.proxima_faca else 60
        projetil.rect.center = (self.rect.centerx + 15 * direcao, self.rect.bottom - altura_lancamento)
        grupo_projeteis_coringa.add(projetil)

    def desenhar(self, tela):
        tela.blit(self.image, self.image.get_rect(midbottom=self.rect.midbottom))


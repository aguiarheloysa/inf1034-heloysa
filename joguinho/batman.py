import pygame

from animacao_batman import carregar_animacoes_batman, carregar_lamina_batman
from animacao_bruce import carregar_animacoes_bruce
from projetil import Projetil


DURACAO_QUADRO_MS = {"parado": 180, "andando": 115, "correndo": 70}
DURACAO_POUSO_MS = 100
DURACAO_POSE_ATAQUE_MS = 60
QUADRO_DISPARO = 2
ALTURA_CORPO_BATMAN = 76


class Batman(pygame.sprite.Sprite):
    def __init__(self, x, y, largura):
        super().__init__()
        self.animacoes = carregar_animacoes_bruce()
        self.transformado = False
        self.ataque = None
        self.tempo_ataque = 0
        self.direcao = 1
        self.acao = "parado"
        self.tempo_animacao = 0
        self.tempo_pouso = 0
        self.image = self.animacoes[self.acao][self.direcao][0]
        self.rect = self.image.get_rect(topleft=(x, y))
        
        self.velocidade_x = 5
        self.velocidade_corrida = 8
        self.velocidade_y = 0
        self.gravidade = 0.8
        self.forca_pulo = -15
        self.no_chao = False
        self.vida = 100
        self.largura = largura

    def transformar(self):
        self.animacoes = carregar_animacoes_batman()
        self.imagem_lamina = carregar_lamina_batman()
        pes = self.rect.midbottom
        self.rect.height = ALTURA_CORPO_BATMAN
        self.rect.midbottom = pes
        self.transformado = True
        self.tempo_animacao = 0
        self.atualizar_animacao(self.acao in ("andando", "correndo"), self.acao == "correndo", 0)

    def update(self, teclas, delta_ms, projeteis, blocos_solidos):
        correndo = teclas[pygame.K_LSHIFT] or teclas[pygame.K_RSHIFT]
        velocidade = self.velocidade_corrida if correndo else self.velocidade_x
        movimento_x = 0
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.direcao = 1
            movimento_x = velocidade
        elif teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.direcao = -1
            movimento_x = -velocidade
        x_anterior = self.rect.x
        self.rect.x += movimento_x

        if self.rect.left < 0: 
            self.rect.left = 0
        if self.rect.right > self.largura: 
            self.rect.right = self.largura

        colisoes = self.rect.collidelistall(blocos_solidos)
        if colisoes and movimento_x > 0:
            self.rect.right = min(blocos_solidos[i].left for i in colisoes)
        elif colisoes and movimento_x < 0:
            self.rect.left = max(blocos_solidos[i].right for i in colisoes)

        estava_no_chao = self.no_chao
        self.velocidade_y += self.gravidade
        rect_anterior = self.rect.copy()
        self.rect.y += self.velocidade_y
        trajeto = rect_anterior.union(self.rect)
        descendo = self.velocidade_y >= 0
        if descendo:
            # Detecta o chão também quando a gravidade ainda não moveu um pixel.
            trajeto.height += 1
        colisoes = trajeto.collidelistall(blocos_solidos)
        self.no_chao = descendo and bool(colisoes)
        if self.no_chao:
            self.rect.bottom = min(blocos_solidos[i].top for i in colisoes)
            self.velocidade_y = 0
        elif colisoes:
            self.rect.top = max(blocos_solidos[i].bottom for i in colisoes)
            self.velocidade_y = 0

        if self.no_chao and not estava_no_chao:
            self.tempo_pouso = DURACAO_POUSO_MS
        else:
            self.tempo_pouso = max(0, self.tempo_pouso - delta_ms)
        self.atualizar_animacao(self.rect.x != x_anterior, correndo, delta_ms)
        if self.ataque is not None:
            self.atualizar_ataque(delta_ms, projeteis)

    def atualizar_animacao(self, andando, correndo, delta_ms):
        if not self.no_chao or self.tempo_pouso > 0:
            acao = "pulo"
        elif andando:
            acao = "correndo" if correndo else "andando"
        else:
            acao = "parado"

        if acao != self.acao:
            self.acao = acao
            self.tempo_animacao = 0
        else:
            self.tempo_animacao += delta_ms

        poses = self.animacoes[acao][self.direcao]
        if acao == "pulo":
            # As poses seguem a subida, o ponto mais alto, a queda e o pouso.
            if self.no_chao:
                quadro = 4
            elif self.velocidade_y < -9:
                quadro = 0
            elif self.velocidade_y < -3:
                quadro = 1
            elif self.velocidade_y < 3:
                quadro = 2
            else:
                quadro = 3
        else:
            quadro = (self.tempo_animacao // DURACAO_QUADRO_MS[acao]) % len(poses)
        self.image = poses[quadro]

    def pular(self):
        if self.no_chao:
            self.velocidade_y = self.forca_pulo
            self.no_chao = False

    def iniciar_ataque(self, ataque):
        if self.transformado and self.ataque is None:
            self.ataque = ataque
            self.tempo_ataque = 0

    def atualizar_ataque(self, delta_ms, projeteis):
        poses = self.animacoes[self.ataque][self.direcao]
        momento_disparo = QUADRO_DISPARO * DURACAO_POSE_ATAQUE_MS
        tempo = self.tempo_ataque + delta_ms
        if self.tempo_ataque < momento_disparo <= tempo:
            # Exibe a pose do disparo mesmo se o tempo do quadro variar.
            tempo = momento_disparo
            self.disparar(projeteis)

        self.tempo_ataque = tempo
        quadro = min(tempo // DURACAO_POSE_ATAQUE_MS, len(poses) - 1)
        self.image = poses[quadro]
        if tempo >= len(poses) * DURACAO_POSE_ATAQUE_MS:
            self.ataque = None

    def disparar(self, grupo_projeteis):
        lancando_lamina = self.ataque == "lâmina"
        imagem = self.imagem_lamina if lancando_lamina else None
        velocidade = 8 if lancando_lamina else 10
        projetil = Projetil(0, 0, velocidade * self.direcao, (255, 215, 100), imagem=imagem)
        projetil.rect.center = (self.rect.centerx + 30 * self.direcao, self.rect.bottom - 61)
        grupo_projeteis.add(projetil)

    def desenhar(self, tela):
        tela.blit(self.image, self.image.get_rect(midbottom=self.rect.midbottom))

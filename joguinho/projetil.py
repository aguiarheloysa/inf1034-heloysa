import pygame

class Projetil(pygame.sprite.Sprite):
    def __init__(self, x, y, velocidade_x, cor=(255, 255, 255), *, imagem=None):
        super().__init__()
        if imagem is None:
            imagem = pygame.Surface((12, 6))
            imagem.fill(cor)
        self.image = imagem
        self.rect = self.image.get_rect(topleft=(x, y))
        self.velocidade_x = velocidade_x

    def update(self, blocos_solidos=(), largura_tela=800):
        self.rect.x += self.velocidade_x
        if (
            self.rect.right < 0
            or self.rect.left > largura_tela
            or self.rect.collidelist(blocos_solidos) != -1
        ):
            self.kill()

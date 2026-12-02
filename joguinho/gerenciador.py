import pygame
from item_coletavel import ItemColetavel

class GerenciadorItens:
    def __init__(self, itens_do_mapa):
        self.grupo_itens = pygame.sprite.Group()
        self.todos_coletados = False
        for tipo, x, y in itens_do_mapa:
            self.grupo_itens.add(ItemColetavel(x, y, tipo))

    def atualizar(self, batman):

        self.grupo_itens.update()

        itens_coletados = pygame.sprite.spritecollide(batman, self.grupo_itens, True)
        
        for item in itens_coletados:
            print(f"Item coletado ({item.tipo}). Restam {len(self.grupo_itens)}.")

        if len(self.grupo_itens) == 0 and not self.todos_coletados:
            self.todos_coletados = True
            print("Todas as evidências coletadas! Coringa liberado!")

        return len(itens_coletados)

    def desenhar(self, tela):
        self.grupo_itens.draw(tela)

    def itens_restantes(self):
        return len(self.grupo_itens)

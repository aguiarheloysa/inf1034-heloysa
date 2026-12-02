import pygame, os, sys
from random import choice

from batman import Batman
from catwoman import Catwoman
from coringa import Coringa
from gerenciador import GerenciadorItens
from mapa import Mapa, TAMANHO_BLOCO
from obstaculo_explosivo import ObstaculoExplosivo

pygame.init()
pasta_jogo = os.path.dirname(__file__)
mapa = Mapa(os.path.join(pasta_jogo, "mapa.txt"))
LARGURA, ALTURA = mapa.tamanho
TELA = pygame.display.set_mode((LARGURA, ALTURA))

pasta_assets = os.path.join(pasta_jogo, 'assets')

imagem_coleta = pygame.image.load(os.path.join(pasta_assets, 'gotham.webp')).convert_alpha()
fundo_coleta = pygame.transform.scale(imagem_coleta, (LARGURA, ALTURA))
fundo_coleta.set_alpha(90)

imagem_duelo = pygame.image.load(os.path.join(pasta_assets, 'gotham-city.jpg')).convert()
fundo_duelo = pygame.transform.smoothscale(imagem_duelo, (LARGURA, ALTURA))

pygame.display.set_caption("Batman 2D - O Resgate de Gotham")

relogio = pygame.time.Clock()
FPS = 60

AZUL_ESCURO = (20, 20, 40)
VERMELHO = (220, 20, 60)
AMARELO = (255, 215, 0)
PRETO = (0, 0, 0)
PONTOS_POR_ITEM = 100
PONTOS_VITORIA = 500


def nova_partida():
    arquivo, largura, marcador = choice((
        ("lixeira.jpg", 46, "T"),
        ("bus.png", 170, "O"),
    ))
    x, y = choice(mapa.posicoes[marcador])
    obstaculo = ObstaculoExplosivo(arquivo, x, y + TAMANHO_BLOCO, largura)
    inicio_x, inicio_y = mapa.posicoes["B"][0]
    return Batman(inicio_x, inicio_y, LARGURA), GerenciadorItens(mapa.itens), (obstaculo,)


batman, gerenciador_itens, obstaculos = nova_partida()
pontuacao = 0
grupo_batman = pygame.sprite.GroupSingle(batman)
grupo_coringa = pygame.sprite.GroupSingle()
grupo_catwoman = pygame.sprite.GroupSingle()
projeteis_batman = pygame.sprite.Group()
projeteis_coringa = pygame.sprite.Group()

fonte = pygame.font.SysFont(None, 24)
controles_movimento = "A/D ou setas (andar)  |  Shift (correr)  |  Espaço (pular)"
texto_controles_bruce = fonte.render(controles_movimento, True, (210, 210, 220))
texto_controles_batman = fonte.render(
    controles_movimento + "  |  F (atirar)  |  G (lançar lâmina)",
    True,
    (210, 210, 220),
)
fonte_vitoria = pygame.font.SysFont(None, 88, bold=True)
mensagem_vitoria = "VITÓRIA, PARABÉNS!"
titulo_vitoria = fonte_vitoria.render(mensagem_vitoria, True, AMARELO)
sombra_vitoria = fonte_vitoria.render(mensagem_vitoria, True, PRETO)
posicao_vitoria = titulo_vitoria.get_rect(center=(LARGURA // 2, ALTURA // 2))
fonte_titulo = pygame.font.SysFont(None, 48)
titulo_fim = fonte_titulo.render("Fim de jogo", True, (255, 255, 255))
texto_reiniciar = fonte.render("Reiniciar jogo", True, PRETO)
botao_reiniciar = pygame.Rect(0, 0, 180, 48)
botao_reiniciar.center = (LARGURA // 2, ALTURA // 2 + 24)
fundo_fim = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
fundo_fim.fill((0, 0, 0, 180))

while True:
    delta_ms = relogio.tick(FPS)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if batman.vida <= 0:
            if (
                evento.type == pygame.MOUSEBUTTONDOWN
                and evento.button == 1
                and botao_reiniciar.collidepoint(evento.pos)
                and not any(obstaculo.explodindo for obstaculo in obstaculos)
            ):
                batman, gerenciador_itens, obstaculos = nova_partida()
                pontuacao = 0
                grupo_batman.add(batman)
                grupo_coringa.empty()
                grupo_catwoman.empty()
                projeteis_batman.empty()
                projeteis_coringa.empty()
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_SPACE:
                batman.pular()
            elif evento.key == pygame.K_f:
                batman.iniciar_ataque("tiro")
            elif evento.key == pygame.K_g:
                batman.iniciar_ataque("lâmina")

    if batman.vida > 0:
        teclas = pygame.key.get_pressed()

        grupo_batman.update(teclas, delta_ms, projeteis_batman, mapa.blocos_solidos)
        if batman.rect.top >= ALTURA:
            batman.vida = 0
        projeteis_batman.update(mapa.blocos_solidos, LARGURA)

    for obstaculo in obstaculos:
        obstaculo.atualizar(batman, delta_ms)

    if batman.vida > 0:
        itens_coletados = gerenciador_itens.atualizar(batman)
        pontuacao += itens_coletados * PONTOS_POR_ITEM

        if gerenciador_itens.todos_coletados and not batman.transformado:
            batman.transformar()
            obstaculos = ()
            x, y = mapa.posicoes["C"][0]
            grupo_coringa.add(Coringa(x, y + TAMANHO_BLOCO, LARGURA))

        coringa = grupo_coringa.sprite
        if coringa is not None:
            grupo_coringa.update(projeteis_coringa, batman.rect.centerx)
            projeteis_coringa.update(mapa.blocos_solidos, LARGURA)

            if pygame.sprite.spritecollide(batman, projeteis_coringa, True):
                batman.vida -= 20
            acertos = pygame.sprite.spritecollide(coringa, projeteis_batman, True)
            coringa.vida = max(0, coringa.vida - 20 * len(acertos))
            if coringa.vida == 0:
                coringa.kill()
                projeteis_coringa.empty()
                if batman.vida > 0:
                    pontuacao += PONTOS_VITORIA
                    grupo_catwoman.add(Catwoman(LARGURA, coringa.rect.bottom, batman.rect.centerx))

        grupo_catwoman.update(delta_ms)

    TELA.fill(AZUL_ESCURO)
    fundo_atual = fundo_duelo if batman.transformado else fundo_coleta
    TELA.blit(fundo_atual, (0, 0))
    mapa.desenhar(TELA)
    texto_controles = texto_controles_batman if batman.transformado else texto_controles_bruce
    TELA.blit(texto_controles, (20, 560))

    grupo_catwoman.draw(TELA)
    for obstaculo in obstaculos:
        obstaculo.desenhar(TELA)
    batman.desenhar(TELA)
    projeteis_batman.draw(TELA)
    gerenciador_itens.desenhar(TELA)

    coringa = grupo_coringa.sprite
    if coringa is not None:
        coringa.desenhar(TELA)
        projeteis_coringa.draw(TELA)
        texto_coringa = fonte.render(f"Coringa: {coringa.vida}", True, VERMELHO)
        TELA.blit(texto_coringa, texto_coringa.get_rect(topright=(LARGURA - 20, 20)))
    elif batman.transformado and batman.vida > 0:
        TELA.blit(sombra_vitoria, posicao_vitoria.move(3, 3))
        TELA.blit(titulo_vitoria, posicao_vitoria)

    texto_vida = fonte.render(f"Vida: {batman.vida}", True, AMARELO)
    TELA.blit(texto_vida, (20, 20))
    texto_pontos = fonte.render(f"Pontos: {pontuacao}", True, AMARELO)
    TELA.blit(texto_pontos, (20, 45))
    
    # texto_itens = fonte.render(f"Evidências Restantes: {gerenciador_itens.itens_restantes()}", True, AMARELO)
    # TELA.blit(texto_itens, (20, 50))

    if batman.vida <= 0 and not any(obstaculo.explodindo for obstaculo in obstaculos):
        TELA.blit(fundo_fim, (0, 0))
        TELA.blit(titulo_fim, titulo_fim.get_rect(center=(LARGURA // 2, ALTURA // 2 - 36)))
        TELA.blit(texto_pontos, texto_pontos.get_rect(midbottom=(LARGURA // 2, botao_reiniciar.top - 4)))
        pygame.draw.rect(TELA, AMARELO, botao_reiniciar, border_radius=8)
        TELA.blit(texto_reiniciar, texto_reiniciar.get_rect(center=botao_reiniciar.center))

    pygame.display.flip()

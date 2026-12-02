from pathlib import Path

import pygame


def recortar_pose(folha, area, pixel_do_fundo):
    recorte = folha.subsurface(area)
    pixels = bytearray(pygame.image.tobytes(recorte, "RGBA"))
    for indice in range(0, len(pixels), 4):
        r, g, b = pixels[indice:indice + 3]
        if pixel_do_fundo(r, g, b):
            pixels[indice + 3] = 0

    pose = pygame.image.frombytes(bytes(pixels), recorte.get_size(), "RGBA")
    return pose.subsurface(pose.get_bounding_rect()).copy()


def carregar_animacoes(arquivo, regioes, pixel_do_fundo, tamanho_quadro, direcao_original):
    caminho = Path(__file__).with_name("assets") / arquivo
    folha = pygame.image.load(str(caminho))
    poses = {
        acao: [recortar_pose(folha, area, pixel_do_fundo) for area in areas]
        for acao, areas in regioes.items()
    }

    largura, altura = tamanho_quadro
    todas_as_poses = [pose for lista in poses.values() for pose in lista]
    escala = min(
        largura / max(pose.get_width() for pose in todas_as_poses),
        altura / max(pose.get_height() for pose in todas_as_poses),
    )

    animacoes = {}
    for acao, lista in poses.items():
        originais = []
        espelhados = []
        for pose in lista:
            tamanho = (round(pose.get_width() * escala), round(pose.get_height() * escala))
            pose = pygame.transform.smoothscale(pose, tamanho)
            quadro = pygame.Surface(tamanho_quadro, pygame.SRCALPHA)
            quadro.blit(pose, pose.get_rect(midbottom=(largura // 2, altura)))
            originais.append(quadro)
            espelhados.append(pygame.transform.flip(quadro, True, False))
        animacoes[acao] = {direcao_original: originais, -direcao_original: espelhados}

    return animacoes

"""Desenho de uma fase, usado durante o jogo e na miniatura do tutorial."""

import pygame

from . import arte, recursos, textos
from .geometria import transformar
from .interface import PRETO, desenhar_texto

RETANGULO_BOTAO_VAI = (820, 14, 189, 189)
ESCALA_DECOR = 0.5
PASSO_LINHA = 45  # distância entre as linhas dos indicadores
PLACA_VIDAS = (22, 868)


def orientada(fase, nome):
    """Imagem de tela cheia espelhada ou girada conforme a fase."""
    escala_x, escala_y = fase.fundo_escala
    superficie = pygame.transform.flip(recursos.imagem(nome), escala_x < 0, escala_y < 0)
    return pygame.transform.rotate(superficie, -fase.fundo_graus)


def desenhar_mundo(
    destino, fase, personagem, fundo, shadow, gotas=(), imagem_gota=None, visitante=None
):
    tema = fase.tema
    destino.blit(fundo, (0, 0))
    for nome, x, inferior in fase.decoracao:  # enfeites em pé, sem colisão
        altura = recursos.imagem(nome).get_height() * ESCALA_DECOR
        recursos.desenhar_sprite(
            destino, nome, (x, inferior - altura / 2), (ESCALA_DECOR, ESCALA_DECOR)
        )
    recursos.desenhar_sprite(
        destino, tema.alvo_imagem,
        transformar(tema.alvo_deslocamento, fase.alvo, fase.alvo_graus),
        (tema.alvo_escala, tema.alvo_escala), fase.alvo_graus,
    )
    for corpo, _ in gotas:
        destino.blit(imagem_gota, imagem_gota.get_rect(center=(corpo.position.x, corpo.position.y)))
    personagem.draw(destino)
    if visitante:
        visitante.draw(destino)  # a esposa, na frente do marido
    destino.blit(shadow, (0, 0))  # sombra sobre o cenário e os personagens


def _placa(destino, linhas, canto):
    """Placa com uma linha de texto por item, a partir do canto superior esquerdo."""
    x, y = canto
    largura = max(recursos.fonte(40).size(linha)[0] for linha in linhas) + 38
    altura = 11 + PASSO_LINHA * len(linhas)
    destino.blit(arte.painel(largura, altura), (x, y))
    for indice, linha in enumerate(linhas):
        desenhar_texto(destino, linha, (x + 19, y + 6 + PASSO_LINHA * indice), 40, PRETO)


def desenhar_painel(destino, fase, vidas, patience, urinando):
    """Textos, barra de paciência (`patience` de 0 a 1) e botão."""
    valores = (
        textos.CONCENTRACAO.format(textos.numero(fase.concentracao)),
        textos.ALCANCE.format(textos.numero(fase.alcance)),
        textos.PRESSAO.format(textos.numero(fase.pressao)),
    )
    _placa(destino, valores, fase.indicadores)
    _placa(destino, (textos.VIDAS.format(vidas),), PLACA_VIDAS)

    barra = arte.barra_paciencia().copy()
    barra.set_alpha(216)
    largura = round(barra.get_width() * min(max(patience, 0.0), 1.0))
    destino.blit(barra, (26, 930), (0, 0, largura, barra.get_height()))
    destino.blit(arte.botao_redondo(urinando), RETANGULO_BOTAO_VAI[:2])

"""Texto e botões."""

import pygame

from . import recursos

CLARO = (224, 224, 224)
CLARO_DESTAQUE = (255, 255, 255)
PRETO = (0, 0, 0)


def desenhar_texto(destino, texto, posicao, tamanho, cor):
    destino.blit(recursos.fonte(tamanho).render(texto, True, cor), posicao)


def desenhar_centralizado(destino, texto, center, tamanho, cor=CLARO):
    """Texto de várias linhas, centralizado na horizontal e na vertical."""
    fonte_texto = recursos.fonte(tamanho)
    linhas = texto.split("\n")
    altura = fonte_texto.get_linesize()
    topo = center[1] - altura * len(linhas) / 2
    for indice, linha in enumerate(linhas):
        if linha:
            superficie = fonte_texto.render(linha, True, cor)
            meio = (center[0], topo + altura * (indice + 0.5))
            destino.blit(superficie, superficie.get_rect(center=meio))


class Botao:
    """Dispara a ação quando o clique começa e termina dentro da área."""

    def __init__(self, retangulo, acao, texto="", tamanho=40, cor=CLARO, destaque=CLARO_DESTAQUE):
        self.rect = pygame.Rect(retangulo)
        self.acao = acao
        self.texto = texto
        self.size = tamanho
        self.color = cor
        self.destaque = destaque
        self._armado = False

    def press(self, posicao):
        self._armado = self.rect.collidepoint(posicao)

    def release(self, posicao):
        armado, self._armado = self._armado, False
        if armado and self.rect.collidepoint(posicao):
            self.acao()

    def draw(self, destino, mouse):
        if self.texto:
            cor = self.destaque if self.rect.collidepoint(mouse) else self.color
            desenhar_centralizado(destino, self.texto, self.rect.center, self.size, cor)

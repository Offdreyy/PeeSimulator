"""Imagens que têm texto, desenhadas pelo jogo para ficarem em português."""

from functools import lru_cache

import pygame
from pygame.math import Vector2

from . import recursos, textos

SUPER_AMOSTRAGEM = 4  # desenha 4x maior e reduz, para suavizar as bordas

# Cada letra: (largura relativa à altura, lista de traços). Um traço é uma
# sequência de pontos com x de 0 a 1 (largura) e y de 0 a 1 (altura).
_VASO = ((0, 0), (0.65, 0), (0.93, 0.09), (1, 0.27), (0.9, 0.45), (0.62, 0.54), (0, 0.55))
LETRAS = {
    "V": (0.62, (((0, 0), (0.5, 1), (1, 0)),)),
    "A": (0.66, (((0, 1), (0.5, 0), (1, 1)), ((0.2, 0.67), (0.8, 0.67)))),
    "I": (0.04, (((0.5, 0), (0.5, 1)),)),
    "P": (0.52, (((0, 1), (0, 0)), _VASO)),
    "R": (0.52, (((0, 1), (0, 0)), _VASO, ((0.4, 0.55), (1, 1)))),
    "E": (0.45, (((1, 0), (0, 0), (0, 1), (1, 1)), ((0, 0.5), (0.8, 0.5)))),
    "!": (0.24, (((1.05, -0.06), (0.62, 0.62)), ((0.46, 0.97), (0.45, 0.98)))),
}


def tracar(superficie, cor, pontos, largura):
    """Linha grossa com pontas e emendas arredondadas."""
    pontos = [Vector2(p) for p in pontos]
    for inicio, fim in zip(pontos, pontos[1:]):
        lado = fim - inicio
        if lado.length_squared() > 0:
            lado = Vector2(-lado.y, lado.x).normalize() * (largura / 2)
            pygame.draw.polygon(
                superficie, cor, (inicio + lado, fim + lado, fim - lado, inicio - lado)
            )
    for ponto in pontos:
        pygame.draw.circle(superficie, cor, ponto, largura / 2)


def _letreiro(texto, altura, espessura, folga):
    """Desenha uma palavra em traços pretos sobre fundo transparente."""
    largura = sum(LETRAS[c][0] * altura for c in texto) + (folga + espessura) * (len(texto) - 1)
    margem = espessura + altura * 0.1
    superficie = pygame.Surface(
        ((largura + 2 * margem) * SUPER_AMOSTRAGEM, (altura + 2 * margem) * SUPER_AMOSTRAGEM), pygame.SRCALPHA
    )
    esquerda = margem
    for posicao_inicial in texto:
        proporcao, tracos = LETRAS[posicao_inicial]
        for pontos in tracos:
            tracar(
                superficie, (0, 0, 0),
                [((esquerda + x * proporcao * altura) * SUPER_AMOSTRAGEM, (margem + y * altura) * SUPER_AMOSTRAGEM)
                 for x, y in pontos],
                espessura * SUPER_AMOSTRAGEM,
            )
        esquerda += proporcao * altura + folga + espessura
    return superficie


@lru_cache(maxsize=None)
def botao_redondo(urinando):
    """Botão verde de começar ou vermelho de parar."""
    if urinando:
        base, rotulo, escuro, clara = "Stop", textos.BOTAO_PARE, (144, 28, 20), (223, 43, 31)
        altura, espessura, folga = 38, 8, 3
    else:
        base, rotulo, escuro, clara = "Go", textos.BOTAO_VAI, (49, 144, 20), (77, 223, 31)
        altura, espessura, folga = 54, 12, 5
    botao = recursos.imagem(base).copy()
    tamanho = botao.get_width()

    # Repinta o miolo (apagando o texto original) e mantém o contorno.
    interno = pygame.Surface((tamanho * SUPER_AMOSTRAGEM, tamanho * SUPER_AMOSTRAGEM), pygame.SRCALPHA)
    pygame.draw.circle(interno, clara, (105.5 * SUPER_AMOSTRAGEM, 103.1 * SUPER_AMOSTRAGEM), 72.9 * SUPER_AMOSTRAGEM)
    fonte_texto = pygame.Surface(interno.get_size(), pygame.SRCALPHA)
    pygame.draw.circle(fonte_texto, escuro, (94 * SUPER_AMOSTRAGEM, 94 * SUPER_AMOSTRAGEM), 84.5 * SUPER_AMOSTRAGEM)
    # BLEND_RGBA_MIN recorta o círculo claro pelo formato do miolo.
    mascara = pygame.Surface(interno.get_size(), pygame.SRCALPHA)
    pygame.draw.circle(mascara, (255, 255, 255), (94 * SUPER_AMOSTRAGEM, 94 * SUPER_AMOSTRAGEM), 84.5 * SUPER_AMOSTRAGEM)
    interno.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    fonte_texto.blit(interno, (0, 0))
    botao.blit(pygame.transform.smoothscale(fonte_texto, (tamanho, tamanho)), (0, 0))

    palavra = pygame.transform.rotate(_letreiro(rotulo, altura, espessura, folga), 4)
    pequeno = (palavra.get_width() // SUPER_AMOSTRAGEM, palavra.get_height() // SUPER_AMOSTRAGEM)
    palavra = pygame.transform.smoothscale(palavra, pequeno)
    botao.blit(palavra, palavra.get_rect(center=(94, 95)))
    return botao


@lru_cache(maxsize=None)
def painel(largura, altura):
    """Placa clara que deixa os indicadores legíveis sobre qualquer cenário."""
    superficie = pygame.Surface((largura, altura), pygame.SRCALPHA)
    area = superficie.get_rect()
    pygame.draw.rect(superficie, (255, 249, 232, 220), area, border_radius=18)
    pygame.draw.rect(superficie, (0, 0, 0), area, 5, border_radius=18)
    return superficie


@lru_cache(maxsize=None)
def barra_paciencia():
    """Barra preta com o texto vazado: o cenário aparece através das letras."""
    barra = pygame.Surface(recursos.imagem("Patience").get_size(), pygame.SRCALPHA)
    barra.fill((0, 0, 0, 255))
    palavra = recursos.fonte(40, negrito=True).render(textos.BARRA_PACIENCIA, True, (0, 0, 0))
    posicao = palavra.get_rect(midleft=(16, barra.get_height() // 2))
    barra.blit(palavra, posicao, special_flags=pygame.BLEND_RGBA_SUB)
    return barra

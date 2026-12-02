"""Monta a tela de tutorial: explicações, miniatura da fase 1 e setas."""

import pygame
from pygame.math import Vector2

from . import recursos, textos
from .arte import SUPER_AMOSTRAGEM, tracar
from .personagem import Personagem
from .fases import FASES
from .desenho import desenhar_painel, desenhar_mundo, orientada
from .interface import desenhar_texto

FUNDO = (23, 24, 35)
BRANCO = (255, 255, 255)
TAMANHO = 40
ESQUERDA = 27
ALTURA_LINHA = 47
PREVIA = pygame.Rect(390, 284, 634, 640)


def _previa(vidas):
    fase = FASES[0]
    tela = pygame.Surface((1024, 1024)).convert()
    desenhar_mundo(
        tela, fase, Personagem(fase.posicao_inicial),
        orientada(fase, fase.tema.fundo), orientada(fase, "Night"),
    )
    desenhar_painel(tela, fase, vidas, 1.0, False)
    return pygame.transform.smoothscale(tela, PREVIA.size)


def _bloco(destino, linhas, topo):
    """Escreve linhas alinhadas à esquerda; `top` é o centro da primeira."""
    altura = recursos.fonte(TAMANHO).get_height()
    for indice, linha in enumerate(linhas):
        y = topo + indice * ALTURA_LINHA - altura // 2
        desenhar_texto(destino, linha, (ESQUERDA, y), TAMANHO, BRANCO)


def _suavizar(pontos, passos=12):
    """Curva (Catmull-Rom) que passa por todos os pontos."""
    pontos = [Vector2(p) for p in pontos]
    pontos = [pontos[0]] + pontos + [pontos[-1]]
    curva = []
    for a, b, c, d in zip(pontos, pontos[1:], pontos[2:], pontos[3:]):
        for passo in range(passos):
            t = passo / passos
            curva.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                       + (3 * b - a - 3 * c + d) * t * t * t)
            )
    curva.append(pontos[-1])
    return curva


def _seta(camada, pontos):
    curva = _suavizar(pontos)
    tracar(camada, BRANCO, [p * SUPER_AMOSTRAGEM for p in curva], 8 * SUPER_AMOSTRAGEM)
    ponta = curva[-1]
    voltar = (curva[-8] - ponta).normalize() * 30
    cabeca = (ponta + voltar.rotate(42), ponta, ponta + voltar.rotate(-42))
    tracar(camada, BRANCO, [p * SUPER_AMOSTRAGEM for p in cabeca], 8 * SUPER_AMOSTRAGEM)


def montar(vidas):
    tela = pygame.Surface((1024, 1024)).convert()
    tela.fill(FUNDO)
    titulo = recursos.fonte(66, negrito=True).render(textos.TUTORIAL_TITULO, True, BRANCO)
    tela.blit(titulo, titulo.get_rect(center=(512, 52)))

    _bloco(tela, (textos.TUTORIAL_OBJETIVO,), 133)
    controles = textos.TUTORIAL_CONTROLES
    _bloco(tela, ("".join(controles),), 227)
    _bloco(tela, textos.TUTORIAL_CONCENTRACAO, 380)
    _bloco(tela, textos.TUTORIAL_ALCANCE, 522)
    _bloco(tela, textos.TUTORIAL_PRESSAO, 616)
    _bloco(tela, textos.TUTORIAL_PACIENCIA, 794)
    tela.blit(_previa(vidas), PREVIA)

    # Posição horizontal do meio de "ângulo" e de "força" na frase.
    fonte_texto = recursos.fonte(TAMANHO)

    def meio_de(indice):
        antes = fonte_texto.size("".join(controles[:indice]))[0]
        return ESQUERDA + antes + fonte_texto.size(controles[indice])[0] / 2

    angulo_x, forca_x = meio_de(1), meio_de(3)
    paciencia_x = ESQUERDA + fonte_texto.size(textos.TUTORIAL_PACIENCIA[-1])[0] + 16

    tamanho = (1024 * SUPER_AMOSTRAGEM, 1024 * SUPER_AMOSTRAGEM)
    camada = pygame.Surface(tamanho, pygame.SRCALPHA)
    camada.fill((255, 255, 255, 0))
    setas = (
        # concentração, alcance e pressão
        ((297, 350), (303, 326), (335, 320), (404, 322)),
        ((296, 494), (340, 430), (368, 376), (408, 352)),
        ((352, 578), (398, 510), (440, 450), (468, 408)),
        # ângulo e força
        ((angulo_x, 256), (angulo_x + 62, 305), (682, 385), (680, 480), (643, 530)),
        ((forca_x, 258), (forca_x + 18, 340), (772, 455), (742, 560), (692, 624)),
        # paciência
        ((paciencia_x, 842), (paciencia_x + 30, 856), (paciencia_x + 45, 882), (400, 890)),
    )
    for pontos in setas:
        _seta(camada, pontos)
    tela.blit(pygame.transform.smoothscale(camada, tela.get_size()), (0, 0))
    return tela

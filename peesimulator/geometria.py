"""Transformações 2D. Eixo Y para baixo; ângulo positivo gira no sentido horário."""

from pygame.math import Vector2


def transformar(local, posicao, graus=0.0, escala=(1.0, 1.0)):
    """Converte um ponto local em ponto do mundo: escala, rotação e translação."""
    ponto = Vector2(local[0] * escala[0], local[1] * escala[1])
    return Vector2(posicao) + ponto.rotate(graus)


def dentro_do_retangulo(ponto, center, metade, graus=0.0, margem=0.0):
    """O ponto (ou um círculo de raio `margin`) toca o retângulo rotacionado?"""
    local = (Vector2(ponto) - center).rotate(-graus)
    dx = max(abs(local.x) - metade[0], 0.0)
    dy = max(abs(local.y) - metade[1], 0.0)
    if margem == 0.0:
        return dx == 0.0 and dy == 0.0
    return dx * dx + dy * dy <= margem * margem

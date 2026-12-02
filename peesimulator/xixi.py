"""Física das gotas (pymunk) e o gerador do jato."""

import math
import random

import pymunk
from pymunk.autogeometry import convex_decomposition

from .geometria import dentro_do_retangulo, transformar

GRAVIDADE = 98.0
AMORTECIMENTO_LINEAR = 0.1  # fração da velocidade perdida por segundo
RAIO = 5.0882
ATRITO = 1.0
INTERVALO_GOTAS = 0.1
SUBPASSOS = 4
# Depois da última gota, o jato ainda conta como ligado por este tempo.
TOLERANCIA_SECA = 3.0


def _area_com_sinal(pontos):
    pares = zip(pontos, pontos[1:] + pontos[:1])
    return sum(ax * by - bx * ay for (ax, ay), (bx, by) in pares) / 2


class SimulacaoXixi:
    """Mundo físico de uma fase: chão, alvo, sensor e gotas."""

    def __init__(self, fase):
        self.fase = fase
        tema = fase.tema
        self.space = pymunk.Space()
        self.space.gravity = (0.0, GRAVIDADE * fase.concentracao)
        self.space.damping = math.exp(-AMORTECIMENTO_LINEAR)
        # [6.1 Listas] lista com as gotas de xixi que estão na tela
        self.gotas = []

        self._adicionar_solido(fase.chao)
        self._adicionar_solido(
            [transformar(p, fase.alvo, fase.alvo_graus) for p in tema.alvo_contorno]
        )
        self._sensor_centro = transformar(
            tema.sensor_centro, fase.alvo, fase.alvo_graus
        )

        self.urinando = False
        self.gerados = 0
        self.pontuacao = 0
        self._angulo = 0.0
        self._forca = 0.0
        self._origem = (0.0, 0.0)
        self._decorrido = 0.0
        self._seco = 0.0  # segundos ligado sem gotas para lançar

    @property
    def escorrendo(self):
        """Jato ligado e ainda com gotas saindo (ou recém-acabadas)."""
        return self.urinando and self._seco < TOLERANCIA_SECA

    def _adicionar_solido(self, contorno):
        pontos = [(float(p[0]), float(p[1])) for p in contorno]
        if _area_com_sinal(pontos) < 0:
            pontos.reverse()
        # O pymunk só aceita polígonos convexos, então os côncavos são divididos.
        for parte in convex_decomposition(pontos + pontos[:1], 0.0):
            forma = pymunk.Poly(self.space.static_body, list(parte))
            forma.friction = ATRITO
            self.space.add(forma)

    def iniciar(self, origem, angle, forca):
        """Limpa o jato anterior e começa um novo."""
        self.limpar()
        self.pontuacao = 0
        self.gerados = 0
        self._origem = (float(origem[0]), float(origem[1]))
        self._angulo = angle
        self._forca = forca
        self._decorrido = 0.0
        self._seco = 0.0
        self.urinando = True

    def parar(self):
        self.urinando = False

    def limpar(self):
        for corpo, forma in self.gotas:
            self.space.remove(corpo, forma)
        self.gotas = []

    def _gerar(self):
        corpo = pymunk.Body(1.0, pymunk.moment_for_circle(1.0, 0.0, RAIO))
        corpo.position = self._origem
        dispersao = random.uniform(-self.fase.pressao, self.fase.pressao)
        direcao = math.radians(self._angulo + dispersao)
        velocidade = self._forca * self.fase.alcance  # massa 1: impulso = velocidade
        corpo.velocity = (velocidade * math.cos(direcao), velocidade * math.sin(direcao))
        forma = pymunk.Circle(corpo, RAIO)
        forma.friction = ATRITO
        self.space.add(corpo, forma)
        self.gotas.append((corpo, forma))
        self.gerados += 1

    def _dentro_do_alvo(self, posicao):
        tema = self.fase.tema
        if tema.sensor_raio is not None:
            dx = posicao[0] - self._sensor_centro.x
            dy = posicao[1] - self._sensor_centro.y
            return math.hypot(dx, dy) <= tema.sensor_raio + RAIO
        return dentro_do_retangulo(
            (posicao[0], posicao[1]), self._sensor_centro, tema.sensor_metade,
            self.fase.alvo_graus, margem=RAIO,
        )

    def update(self, dt):
        """Avança a simulação. Devolve (gotas lançadas, gotas que acertaram)."""
        lancou = 0
        if self.urinando:
            if self.gerados >= self.fase.limite_gotas:
                self._seco += dt
            self._decorrido += dt
            while self._decorrido >= INTERVALO_GOTAS - 1e-9:
                self._decorrido -= INTERVALO_GOTAS
                if self.gerados < self.fase.limite_gotas:
                    self._gerar()
                    lancou += 1

        acertos = 0
        for _ in range(SUBPASSOS):
            self.space.step(dt / SUBPASSOS)
            restantes = []
            for corpo, forma in self.gotas:
                if self._dentro_do_alvo(corpo.position):
                    self.space.remove(corpo, forma)
                    acertos += 1
                else:
                    restantes.append((corpo, forma))
            self.gotas = restantes
        self.pontuacao += acertos
        return lancou, acertos

    @property
    def completo(self):
        return self.pontuacao >= self.fase.limite_gotas

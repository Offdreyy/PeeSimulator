"""A esposa: o desenho dela e as cenas da chinelada e do beijo."""

import math

import pygame
from pygame.math import Vector2

from . import recursos, textos

# Posições no referencial do personagem (a mesma `position` do marido), com ela
# olhando para a direita. As imagens são geradas por tools/gerar_arte.py.
ESCALA = 0.5
CENTRO_CORPO = (-10, -60)
OMBRO = (8, -118)
BRACO_DO_OMBRO = (80, 0)  # do ombro ao centro da imagem do braço
PES = (0, 150)  # ponto em torno do qual ela se inclina
CENTRO_CAPACETE = (-8, -222)
ESCALA_CAPACETE = ESCALA * 1.16  # maior que o dele, por causa dos bobes
CENTRO_TANQUE = (-50, -108)

CABECA = (0, -200)  # cabeça do marido, em pé

# Momentos das cenas, em segundos
CHEGADA = 0.7
LEVANTAR = 1.0
IMPACTO = 1.08
BEIJO = 1.0

BRACO_REPOUSO = -60.0
BRACO_ALTO = -145.0
BRACO_BATIDA = -39.0
BRACO_DEPOIS = -75.0
BRACO_ABRACO = -8.0

ROSA = (255, 84, 138)


def draw(destino, posicao, virado=1, braco=BRACO_REPOUSO, feliz=False, inclinacao=0.0,
         capacete=False):
    """Desenha a esposa. `facing` é 1 (direita) ou -1 (esquerda).

    `arm` é o ângulo do braço da frente (`None` desenha só o corpo), `happy`
    troca a cara brava e o chinelo pela versão contente, `tilt` a inclina e
    `helmet` acrescenta o capacete e o oxigênio.
    """
    posicao = Vector2(posicao)
    pivo = posicao + PES
    escala = (ESCALA * virado, ESCALA)

    def posicionar(x, y):
        return pivo + (posicao + (x * virado, y) - pivo).rotate(inclinacao)

    humor = "Happy" if feliz else ""
    if capacete:
        recursos.desenhar_sprite(destino, "Tank", posicionar(*CENTRO_TANQUE), escala, inclinacao)
    recursos.desenhar_sprite(destino, "Wife" + humor, posicionar(*CENTRO_CORPO), escala, inclinacao)
    if capacete:
        recursos.desenhar_sprite(
            destino, "Helmet", posicionar(*CENTRO_CAPACETE),
            (ESCALA_CAPACETE * virado, ESCALA_CAPACETE), inclinacao,
        )
    if braco is None:
        return
    deslocamento = Vector2(BRACO_DO_OMBRO).rotate(braco)
    center = posicionar(OMBRO[0] + deslocamento.x, OMBRO[1] + deslocamento.y)
    recursos.desenhar_sprite(
        destino, "WifeArm" + humor, center, escala, braco * virado + inclinacao
    )


def _estrela(center, externo, interno, pontos=11, giro=0.0):
    cantos = []
    for indice in range(pontos * 2):
        raio = externo if indice % 2 == 0 else interno
        canto = Vector2(raio, 0).rotate(giro + indice * 180 / pontos)
        cantos.append(Vector2(center) + canto)
    return cantos


def _coracao(center, tamanho):
    cantos = []
    for indice in range(36):
        t = math.tau * indice / 36
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t)
              - math.cos(4 * t))
        cantos.append(Vector2(center) + Vector2(x, y) * (tamanho / 16))
    return cantos


def desenhar_coracao(destino, center, tamanho):
    pygame.draw.polygon(destino, (0, 0, 0), _coracao(center, tamanho + 5))
    pygame.draw.polygon(destino, ROSA, _coracao(center, tamanho))


def _palavra(destino, texto, center, tamanho, cor):
    palavra = recursos.fonte(tamanho, negrito=True).render(texto, True, cor)
    palavra = pygame.transform.rotate(palavra, 10)
    destino.blit(palavra, palavra.get_rect(center=Vector2(center)))


def desenhar_impacto(destino, center, tamanho=1.0):
    """Estrela do golpe, com a onomatopeia."""
    for cor, crescer in (((0, 0, 0), 8), ((255, 213, 40), 0)):
        pygame.draw.polygon(
            destino, cor,
            _estrela(center, 92 * tamanho + crescer, 55 * tamanho + crescer * 0.6),
        )
    _palavra(destino, textos.TAPA, center, round(46 * tamanho), (190, 20, 20))


def desenhar_estalo(destino, center, tamanho=1.0):
    """Coração grande, com a onomatopeia do beijo."""
    desenhar_coracao(destino, center, 96 * tamanho)
    _palavra(
        destino, textos.ESTALO, Vector2(center) + (0, -14 * tamanho),
        round(36 * tamanho), (255, 255, 255),
    )


def desenhar_tontura(destino, cabeca, tempo):
    """Estrelinhas girando em volta da cabeça."""
    for indice in range(3):
        angle = tempo * 5 + indice * math.tau / 3
        mancha = Vector2(cabeca) + (math.cos(angle) * 62, -52 + math.sin(angle) * 18)
        pygame.draw.polygon(destino, (0, 0, 0), _estrela(mancha, 18, 8, 5, -90))
        pygame.draw.polygon(destino, (255, 225, 60), _estrela(mancha, 13, 5, 5, -90))


def _suavizar_saida(t):
    return 1 - (1 - t) ** 3


def _entre(inicio, fim, comeco, termino, tempo):
    t = min(max((tempo - comeco) / (termino - comeco), 0.0), 1.0)
    return inicio + (fim - inicio) * t


class Visita:
    """A esposa chega pulando e o marido se endireita para recebê-la."""

    distancia = 150  # onde ela cai, em relação ao marido
    duracao = 1.9

    def __init__(self, personagem, lado=None):
        self.character = personagem
        # Ela fica à esquerda dele, a não ser que não caiba na tela (ou que a
        # fase peça um lado).
        if lado is None:
            lado = -1 if personagem.position.x - self.distancia >= 110 else 1
        self.lado = lado
        self.time = 0.0
        self._angulo_inicial = (personagem.angle + 180) % 360 - 180

    @property
    def terminou(self):
        return self.time >= self.duracao - 1e-9

    def _avancar(self, dt):
        self.time += dt
        giro = _suavizar_saida(min(self.time / CHEGADA, 1.0))
        self.character.angle = self._angulo_inicial * (1 - giro)

    def _posicao(self, distancia=None):
        distancia = self.distancia if distancia is None else distancia
        fim = self.character.position.x + self.lado * distancia
        inicio = -110 if self.lado < 0 else 1134
        t = min(self.time / CHEGADA, 1.0)
        x = inicio + (fim - inicio) * _suavizar_saida(t)
        y = self.character.position.y - 150 * math.sin(math.pi * t)
        return Vector2(x, y)

    def tremer(self):
        return (0, 0)


class Chinelada(Visita):
    """Ela levanta o chinelo e acerta o marido."""

    def __init__(self, personagem, lado=None):
        super().__init__(personagem, lado)
        self.acerto = False

    def update(self, dt):
        """Avança a cena. Devolve True no quadro em que o chinelo acerta."""
        self._avancar(dt)
        impacto = not self.acerto and self.time >= IMPACTO - 1e-9
        if impacto:
            self.acerto = True
        if self.acerto:
            desde = self.time - IMPACTO
            self.character.balanco = (
                -self.lado * 25 * math.exp(-3.5 * desde) * math.cos(12 * desde)
            )
        return impacto

    def _braco(self):
        if self.time < CHEGADA:
            return BRACO_REPOUSO
        if self.time < LEVANTAR:
            return _entre(BRACO_REPOUSO, BRACO_ALTO, CHEGADA, LEVANTAR, self.time)
        if self.time < IMPACTO + 0.2:
            return _entre(BRACO_ALTO, BRACO_BATIDA, LEVANTAR, IMPACTO, self.time)
        return _entre(BRACO_BATIDA, BRACO_DEPOIS, IMPACTO + 0.2, self.duracao, self.time)

    def draw(self, destino):
        """A esposa em si (vai por baixo da sombra do cenário)."""
        draw(
            destino, self._posicao(), -self.lado, self._braco(),
            capacete=self.character.capacete,
        )

    def desenhar_efeitos(self, destino):
        if not self.acerto:
            return
        desde = self.time - IMPACTO
        cabeca = self.character.position + CABECA
        desenhar_tontura(destino, cabeca, desde)
        if desde < 0.55:
            # A estrela aparece do outro lado da cabeça, sem esconder o chinelo.
            estrela = cabeca + (-self.lado * 105, -20)
            tamanho = 0.9
            dentro = min(max(estrela.x, 92), 932)
            if dentro != estrela.x:  # não cabe ao lado: sobe, se houver espaço
                tamanho = 0.7
                estrela.y = cabeca.y - 125 if cabeca.y > 195 else estrela.y
            desenhar_impacto(destino, (dentro, max(estrela.y, 70)), tamanho)

    def tremer(self):
        """Deslocamento da tela logo depois do golpe."""
        desde = self.time - IMPACTO
        if not self.acerto or desde >= 0.35:
            return (0, 0)
        intensidade = 1 - desde / 0.35
        return (
            round(math.sin(desde * 90) * 16 * intensidade),
            round(math.cos(desde * 70) * 11 * intensidade),
        )


class Beijo(Visita):
    """O marido se vira para ela, ganha um beijo e pula de alegria."""

    distancia = 175
    close = 142  # distância entre os dois na hora do beijo

    def __init__(self, personagem, lado=None):
        super().__init__(personagem, lado)
        self.beijou = False

    def _reclinar(self):
        """De 0 (em pé) a 1 (inclinados um para o outro)."""
        if self.time < 1.35:
            return _entre(0.0, 1.0, CHEGADA, BEIJO, self.time)
        return _entre(1.0, 0.0, 1.35, 1.5, self.time)

    def update(self, dt):
        """Avança a cena. Devolve True no quadro do beijo."""
        self._avancar(dt)
        marido = self.character
        if self.time >= CHEGADA:
            marido.virado = self.lado
            marido.feliz = True
        marido.balanco = self.lado * 8 * self._reclinar()
        pulo = self.time - 1.4
        # Dois pulinhos; a folga evita sobrar altura por erro de arredondamento.
        pulando = 0 < pulo < 0.499
        marido.elevacao = 34 * abs(math.sin(math.pi * pulo / 0.25)) if pulando else 0.0
        kiss = not self.beijou and self.time >= BEIJO - 1e-9
        if kiss:
            self.beijou = True
        return kiss

    def pular(self):
        """Salta para o fim da cena."""
        self.update(max(0.0, self.duracao - self.time))

    def _posicao_esposa(self):
        if self.time < 1.35:
            distancia = _entre(self.distancia, self.close, CHEGADA, BEIJO, self.time)
        else:
            distancia = _entre(self.close, 150, 1.35, 1.5, self.time)
        return self._posicao(distancia)

    def draw(self, destino):
        if self.time < 1.35:  # abraça e depois levanta a mão, comemorando
            braco = _entre(BRACO_REPOUSO, BRACO_ABRACO, CHEGADA, BEIJO, self.time)
        else:
            braco = _entre(BRACO_ABRACO, BRACO_REPOUSO, 1.35, 1.5, self.time)
        draw(
            destino, self._posicao_esposa(), -self.lado, braco,
            feliz=True, inclinacao=-self.lado * 8 * self._reclinar(),
            capacete=self.character.capacete,
        )

    def desenhar_efeitos(self, destino):
        if not self.beijou:
            return
        desde = self.time - BEIJO
        marido = self.character.position
        esposa = self._posicao_esposa()
        meio = Vector2((marido.x + esposa.x) / 2, marido.y + CABECA[1])
        if self.terminou:  # três corações ficam parados sobre o casal
            for x, y, tamanho in ((-48, -78, 18), (4, -108, 24), (54, -76, 16)):
                desenhar_coracao(destino, meio + (x, y), tamanho)
            return
        for indice in range(5):
            idade = desde - indice * 0.12
            if idade >= 0:
                mancha = meio + (
                    (indice - 2) * 34 + math.sin(idade * 6 + indice) * 14,
                    -60 - idade * 150,
                )
                desenhar_coracao(destino, mancha, 10 + 12 * min(idade * 3, 1.0))
        if desde < 0.55:
            # Do outro lado do marido; se não couber ali, ao lado dela.
            x = marido.x - self.lado * 150
            if not 95 <= x <= 800:
                x = esposa.x + self.lado * 130
            desenhar_estalo(destino, (min(max(x, 95), 929), max(meio.y - 10, 95)), 0.9)

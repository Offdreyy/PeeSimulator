"""Dados das nove fases (posições, colisões e parâmetros do jato)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Tema:
    """Visual, sons e alvo compartilhados pelas fases de um mesmo cenário."""

    fundo: str
    music: str
    som_acerto: str
    alvo_imagem: str
    alvo_escala: float
    alvo_deslocamento: tuple
    alvo_contorno: tuple  # polígono sólido do alvo, relativo à posição dele
    sensor_centro: tuple  # área que conta a gota, relativa à posição do alvo
    sensor_metade: tuple = None  # sensor retangular: meia largura e meia altura
    sensor_raio: float = None  # sensor circular
    capacete: bool = False  # o casal usa capacete de astronauta


@dataclass(frozen=True)
class Fase:
    tema: Tema
    concentracao: float  # "Concentração": multiplica a gravidade
    alcance: float  # "Alcance": multiplica a força
    pressao: float  # "Pressão": dispersão em graus
    limite_gotas: int  # gotas por jato; todas precisam acertar o alvo
    posicao_inicial: tuple
    alvo: tuple
    chao: tuple  # polígono sólido do chão (ou teto), em coordenadas da tela
    alvo_graus: float = 0.0
    fundo_escala: tuple = (1.0, 1.0)
    fundo_graus: float = 0.0
    lado_esposa: int = None  # lado de onde a esposa chega: -1, 1 ou automático
    decoracao: tuple = ()  # enfeites sem colisão: (imagem, x do meio, y da base)
    indicadores: tuple = (22, 28)  # canto da placa de indicadores


def _deslocar(pontos, dx, dy):
    return tuple((x + dx, y + dy) for x, y in pontos)


def _caixa(cx, cy, hx, hy):
    return ((cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy))


BANHEIRO = Tema(
    fundo="Bathroom",
    music="City",
    som_acerto="WaterHit",
    alvo_imagem="Toilet",
    alvo_escala=0.333941,
    alvo_deslocamento=(0.0, 0.0),
    alvo_contorno=_deslocar(
        (
            (737.419, 644.173), (724.407, 651.828), (743.332, 712.125),
            (780.743, 728.85), (756.976, 768.462), (838.84, 768.021),
            (879.05, 645.31), (868.812, 642.466), (846.06, 709.016),
            (755.62, 707.878),
        ),
        -833.0, -645.992,
    ),
    sensor_centro=(-30.5356, 26.9432),
    sensor_metade=(54.5391, 14.4717),
)

FLORESTA = Tema(
    fundo="Forest",
    music="Forest",
    som_acerto="Bush",
    alvo_imagem="Bush",
    alvo_escala=0.44853,
    alvo_deslocamento=(-30.0225, 58.4407),
    alvo_contorno=_deslocar(
        ((795.484, 869.526), (790.339, 877.612), (800.63, 879.817)),
        -833.0, -645.992,
    ),
    sensor_centro=(-31.2707, 87.9559),
    sensor_raio=91.5415,
)

LUA = Tema(
    fundo="Moon",
    music="Moon",
    som_acerto="WaterHit",
    alvo_imagem="Crater",
    alvo_escala=0.44853,
    alvo_deslocamento=(-30.0225, 58.4407),
    alvo_contorno=_deslocar(
        (
            (724.508, 664.109), (701.72, 756.731), (911.222, 759.671),
            (881.818, 667.785), (862.706, 664.109), (872.262, 728.062),
            (739.21, 727.327), (739.945, 659.698),
        ),
        -833.0, -645.992,
    ),
    sensor_centro=(-29.8005, 66.6383),
    sensor_metade=(72.0028, 35.3228),
    capacete=True,
)

_CHAO = _caixa(511.059, 906.312, 536.154, 145.422)

# Plataforma em degrau das fases da floresta, relativa à origem do chão.
_DEGRAU = _deslocar(
    (
        (-187.201, 131.059), (323.875, 131.059), (348.928, 638.795),
        (885.057, 637.125), (886.727, 764.059), (-172.169, 760.718),
    ),
    -356.679, -616.609,
)
_DEGRAU_ESQUERDO = tuple((511.059 + x, 906.312 + y) for x, y in _DEGRAU)
_DEGRAU_DIREITO = tuple((511.059 - x, 906.312 + y) for x, y in _DEGRAU)

# [6.1 Tuplas] as 9 fases, em tuplas de dados que não mudam
FASES = (
    Fase(BANHEIRO, concentracao=1, alcance=1, pressao=1, limite_gotas=30,
          posicao_inicial=(342.459, 627.053), alvo=(692.764, 645.979), chao=_CHAO),
    Fase(BANHEIRO, concentracao=4, alcance=1, pressao=1, limite_gotas=30,
          posicao_inicial=(188.459, 627.053), alvo=(801.764, 645.979), chao=_CHAO),
    Fase(BANHEIRO, concentracao=0.7, alcance=5, pressao=3, limite_gotas=20,
          posicao_inicial=(237.459, 627.053), alvo=(801.764, 509.979), chao=_CHAO),
    Fase(FLORESTA, concentracao=1.5, alcance=1, pressao=5, limite_gotas=50,
          posicao_inicial=(154.38, 289.703), alvo=(831.827, 817.293), chao=_DEGRAU_ESQUERDO,
          indicadores=(432, 16),
          decoracao=(("Tent", 384, 436), ("Campfire", 600, 958),
                 ("Backpack", 972, 950))),
    Fase(FLORESTA, concentracao=1, alcance=3, pressao=0, limite_gotas=50,
          posicao_inicial=(365.861, 787.496), alvo=(857.855, 303.232), chao=_DEGRAU_DIREITO,
          fundo_escala=(-1.0, 1.0),
          decoracao=(("Tent", 122, 922), ("Campfire", 615, 958),
                 ("Backpack", 600, 428))),
    Fase(FLORESTA, concentracao=1, alcance=1, pressao=10, limite_gotas=20,
          posicao_inicial=(593.609, 286.449), alvo=(389.344, 827.054), chao=_DEGRAU_DIREITO,
          fundo_escala=(-1.0, 1.0), lado_esposa=1,
          decoracao=(("Tent", 846, 440), ("Campfire", 728, 955),
                 ("Backpack", 565, 945))),
    Fase(LUA, concentracao=0.2, alcance=2, pressao=2, limite_gotas=30,
          posicao_inicial=(198.356, 601.141), alvo=(791.759, 633.675),
          chao=_caixa(496.3142, 878.0676, 547.172, 143.431),
          decoracao=(("Rocket", 880, 695), ("Balloons", 480, 655))),
    Fase(LUA, concentracao=-0.8, alcance=1, pressao=3, limite_gotas=30,
          posicao_inicial=(169.516, 774.183), alvo=(827.809, 514.709),
          chao=_caixa(510.734366, 189.505, 547.172, 219.303),
          alvo_graus=180.0, fundo_graus=180.0,
          decoracao=(("Rocket", 882, 1000),)),
    Fase(LUA, concentracao=1, alcance=2, pressao=0, limite_gotas=30,
          posicao_inicial=(915.76, 691.267), alvo=(74.3555, 107.339),
          chao=_caixa(507.12938, 924.9334, 547.172, 100.337),
          alvo_graus=180.0, indicadores=(432, 16),
          decoracao=(("Rocket", 175, 790), ("Balloons", 500, 720))),
)

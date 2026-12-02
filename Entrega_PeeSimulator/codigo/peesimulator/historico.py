"""Histórico de partidas salvo em arquivo de texto (historico.txt).

Cada linha do arquivo tem o formato: data;jogador;resultado;fase;vidas
Cada partida, na memória, é um dicionário com essas mesmas chaves.
"""

import sys
from datetime import datetime
from pathlib import Path

# Rodando como .exe, o arquivo fica ao lado do programa; no código-fonte, na pasta do projeto.
if getattr(sys, "frozen", False):
    ARQUIVO = Path(sys.executable).resolve().parent / "historico.txt"
else:
    ARQUIVO = Path(__file__).resolve().parent.parent / "historico.txt"
# [6.1 Tuplas] ordem fixa das colunas do arquivo
CAMPOS = ("data", "jogador", "resultado", "fase", "vidas")  # tupla: ordem das colunas
MAX_EXIBIDAS = 10
NOME_MAX = 12


# [6.1 Funções] funções do grupo: validar_nome, nova_partida, gravar_partida, ler_historico e resumo
def validar_nome(nome):
    """Confere o nome digitado. Devolve o texto do erro, ou None se estiver certo."""
    nome = nome.strip()
    if not nome:
        return "Digite um nome para continuar."
    for letra in nome:
        if not (letra.isalnum() or letra == " "):
            return "Use apenas letras, números e espaços."
    return None


def nova_partida(jogador, venceu, etapa, vidas):
    """Monta o dicionário de uma partida terminada."""
    # [6.1 Dicionários] cada partida é um dicionário (data, jogador, resultado, fase, vidas)
    return {
        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "jogador": jogador.strip(),
        "resultado": "Vitória" if venceu else "Derrota",
        "fase": etapa,
        "vidas": vidas,
    }


def gravar_partida(registro):
    """Acrescenta uma partida ao arquivo. Retorna False se não conseguir gravar."""
    linha = ";".join(str(registro[field]) for field in CAMPOS)
    try:
        # [6.1 Arquivos: ESCRITA] abre o historico.txt em modo append e grava a partida
        with open(ARQUIVO, "a", encoding="utf-8") as arquivo_aberto:
            arquivo_aberto.write(linha + "\n")
    except OSError:
        return False
    return True


def ler_historico():
    """Lê o arquivo e devolve uma lista de dicionários (vazia se não existir).

    Linhas estragadas são ignoradas em vez de derrubar o jogo.
    """
    # [6.1 Listas] lista de dicionários com as partidas lidas do arquivo
    partidas = []
    try:
        # [6.1 Arquivos: LEITURA] abre o historico.txt em modo leitura
        with open(ARQUIVO, "r", encoding="utf-8") as arquivo_aberto:
            linhas = arquivo_aberto.readlines()
    except (OSError, UnicodeDecodeError):
        return partidas
    # [6.1 for] percorre cada linha lida do historico.txt
    for linha in linhas:
        partes = linha.strip().split(";")
        if len(partes) != len(CAMPOS):
            continue
        registro = dict(zip(CAMPOS, partes))
        try:
            registro["fase"] = int(registro["fase"])
            registro["vidas"] = int(registro["vidas"])
        except ValueError:
            continue
        partidas.append(registro)
    return partidas


def resumo(partidas):
    """Devolve (total, vitórias, melhor fase alcançada)."""
    vitorias = 0
    melhor = 0
    for partida in partidas:
        if partida["resultado"] == "Vitória":
            vitorias += 1
        melhor = max(melhor, partida["fase"])
    return len(partidas), vitorias, melhor

"""Todos os textos que aparecem no jogo."""

# Botões redondos: as letras são desenhadas à mão pelo jogo. Ao trocar uma
# palavra, acrescente as letras que faltarem em art.GLYPHS.
BOTAO_VAI = "VAI!"
BOTAO_PARE = "PARE!"

# Menu
JOGAR = "Jogar"
COMECAR = "Clique aqui para jogar"
HISTORICO = "Histórico"
SAIR = "Sair"
VOLTAR = "Voltar"

# Histórico
TITULO_HISTORICO = "HISTÓRICO"
RESUMO_HISTORICO = "Partidas: {}   Vitórias: {}   Melhor fase: {}"
HISTORICO_VAZIO = "Nenhuma partida registrada ainda."
LINHA_HISTORICO = "{data}  -  {jogador}  -  {resultado}  -  fase {fase}  -  vidas {vidas}"

# Nome do jogador
TITULO_NOME = "Qual é o seu nome?"
DICA_NOME = "Até 12 letras ou números. Enter confirma."
CONFIRMAR_NOME = "Começar"

# Tutorial (cada item da lista é uma linha na tela)
TUTORIAL_TITULO = "Tutorial"
TUTORIAL_OBJETIVO = "Não deixe cair nenhuma gota fora do vaso."
# As setas de ângulo e força apontam a partir das palavras do meio e do fim.
TUTORIAL_CONTROLES = ("Use o mouse para ajustar o ", "ângulo", " e a ", "força", ".")
TUTORIAL_CONCENTRACAO = ("A velocidade com", "que o xixi cai.")
TUTORIAL_ALCANCE = ("Até onde ele vai.",)
TUTORIAL_PRESSAO = ("O quanto as gotas", "se espalham.")
TUTORIAL_PACIENCIA = ("Se acabar, sua", "esposa te bate.")

# Durante a fase
CONCENTRACAO = "Concentração: {}"
ALCANCE = "Alcance: {}"
PRESSAO = "Pressão: {}"
VIDAS = "Vidas: {}"
BARRA_PACIENCIA = "Paciência dela"
TAPA = "PAF!"
ESTALO = "ESTALO!"

# Vitória e derrota
FASE_VENCIDA = (
    "NEM UMA GOTA FORA! ESSE É O MEU MARIDO",
    "HOJE VAMOS FAZER AMOR!",
    "ASSIM EU ME APAIXONO DE NOVO",
)
# Ao vencer a última fase de um cenário (a chave é o número da fase), este aviso
# aparece abaixo da frase.
# [6.1 Dicionários] número da fase -> aviso do próximo capítulo
PROXIMO_CAPITULO = {
    3: "PRÓXIMA PARADA: ACAMPAMENTO DO CASAL",
    6: "PRÓXIMA PARADA: LUA DE MEL",
}
PROXIMA_FASE = "Clique para a próxima fase"
TENTAR_DE_NOVO = "Clique aqui para tentar de novo"
FASE_PERDIDA = (
    "VOCÊ LEVOU UMA CHINELADA",
    "HOJE VOCÊ DORME NO SOFÁ",
    "VAI LIMPAR TUDO",
    "O CHINELO CANTOU",
    "ELA PERDEU A PACIÊNCIA",
    "AMOR, EU JURO QUE TENTEI",
    "NEM ADIANTA PEDIR DESCULPA",
    "ELA BEM QUE AVISOU",
    "BEM NO PÉ DA ORELHA",
    "AI, AI, AI",
)

FIM_DE_JOGO = "FIM DE JOGO\n\nSUA ESPOSA PEDIU DIVÓRCIO"
VOLTAR_FASE_1 = "Clique aqui para voltar à fase 1"

VITORIA_FINAL = (
    "VOCÊ VENCEU!!\n\nNENHUMA GOTA FORA DO VASO:\n"
    "SEU CASAMENTO ESTÁ SALVO"
)
JOGAR_DE_NOVO = "Clique aqui para jogar de novo"


def numero(valor):
    """Número no formato brasileiro: 0,7 em vez de 0.7."""
    return f"{valor:g}".replace(".", ",")

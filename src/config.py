"""Constantes globais do jogo: tela, cores, regras, estados e caminhos de arquivos."""

import os

import pygame

# Tela
LARGURA, ALTURA = 900, 600
FPS = 60
TITULO_JANELA = "Real or AI?"

# Regras gerais
VIDAS_INICIAIS = 3
TEMPO_LIMITE = 150  # segundos para a partida inteira (só corre enquanto o jogador analisa um texto)
TEMPO_ALERTA = 20   # abaixo disso o cronômetro fica vermelho
TAMANHO_MAX_NOME = 12
TOP_RANKING = 5

# Cores
FUNDO = (18, 22, 34)
PAINEL = (30, 36, 54)
BRANCO = (240, 240, 240)
CINZA = (150, 158, 175)
AZUL = (70, 120, 220)
ROXO = (140, 90, 220)
VERDE = (60, 180, 100)
VERMELHO = (210, 70, 70)
AMARELO = (230, 190, 70)

# Estados
MENU = "menu"
JOGANDO = "jogando"
FEEDBACK = "feedback"
FIM = "fim"

# Motivos de encerramento da partida
VITORIA = "vitoria"
SEM_VIDAS = "sem_vidas"
SEM_TEMPO = "sem_tempo"

# Botões de resposta (Humano / IA)
BTN_HUMANO = pygame.Rect(150, 470, 280, 70)
BTN_IA = pygame.Rect(470, 470, 280, 70)

# Dificuldade
NIVEIS = ["facil", "medio", "dificil"]
NOME_DIFICULDADE = {"facil": "Fácil", "medio": "Médio", "dificil": "Difícil"}
NOME_ORIGEM = {"humano": "Humano", "ia": "Inteligência Artificial"}

MSG_DIFICIL_TITULO = "Nem sempre é possível distinguir!"
MSG_DIFICIL_TEXTO = "Um texto bem escrito não é necessariamente produzido por IA, assim como um texto informal não é necessariamente humano. A linguagem, sozinha, não permite confirmar a autoria."

# Rodadas e pontuação por nível
RODADAS_POR_NIVEL = 2
PONTOS_POR_NIVEL = {"facil": 15, "medio": 35, "dificil": 50}

# Detector automático simulado: chance de o detector acertar em cada nível.
# Quanto mais difícil o texto, menos confiável o detector fica.
PRECISAO_DETECTOR = {"facil": 0.8, "medio": 0.6, "dificil": 0.4}
CONFIANCA_MIN, CONFIANCA_MAX = 60, 97  # a "certeza" exibida não tem relação com o acerto

# Caminhos dos arquivos (relativos à raiz do projeto, para funcionar de qualquer pasta)
PASTA_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_DADOS = os.path.join(PASTA_RAIZ, "data")
ARQUIVO_CONTEUDOS = os.path.join(PASTA_DADOS, "conteudos.json")
ARQUIVO_RECORDE = os.path.join(PASTA_DADOS, "recorde.txt")
ARQUIVO_RANKING = os.path.join(PASTA_DADOS, "ranking.txt")

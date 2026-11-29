"""Testes das regras do jogo (src/funcoes.py) e da leitura/gravação de arquivos (src/dados.py)."""

import random

import pytest

from src.config import (
    ARQUIVO_CONTEUDOS, FIM, JOGANDO, NIVEIS, PONTOS_POR_NIVEL, RODADAS_POR_NIVEL,
    SEM_TEMPO, SEM_VIDAS, TAMANHO_MAX_NOME, TEMPO_LIMITE, VIDAS_INICIAIS, VITORIA,
)
from src.dados import (
    carregar_conteudos, carregar_ranking, carregar_recorde, conteudo_valido, ler_linha_ranking,
    limpar_nome, salvar_no_ranking, salvar_recorde,
)
from src.funcoes import (
    atualizar_tempo, avancar, calcular_aproveitamento, digitar_nome, formatar_tempo,
    mensagem_desempenho, novo_jogo, outra_origem, reflexao_detector, responder,
    simular_detector, sortear_rodadas,
)
from src.telas import quebrar_texto


# ---------- auxiliares ----------

def conteudo(origem="humano", dificuldade="facil", texto="texto"):
    """Cria um conteúdo de exemplo para os testes."""
    return {"texto": texto, "origem": origem, "dificuldade": dificuldade, "explicacao": "explicação"}


@pytest.fixture
def conteudos():
    """Banco real de conteúdos do jogo."""
    return carregar_conteudos(ARQUIVO_CONTEUDOS)


def jogo_controlado(origem="humano", dificuldade="facil", palpite="humano", rodadas=1):
    """Cria uma partida com rodadas e detector conhecidos (sem sorteio)."""
    return {
        "rodadas": [conteudo(origem, dificuldade, f"t{i}") for i in range(rodadas)],
        "detector": [{"palpite": palpite, "confianca": 90} for _ in range(rodadas)],
        "indice": 0, "pontos": 0, "vidas": VIDAS_INICIAIS, "acertos": 0,
        "tempo_restante": float(TEMPO_LIMITE), "acertou": None,
        "desconfiou_e_acertou": 0, "enganado_pelo_detector": 0, "motivo_fim": None,
        "nome": "", "salvo": False, "novo_recorde": False,
    }


class FonteFalsa:
    """Imita pygame.font.Font: cada caractere ocupa 10 pixels."""

    def size(self, texto):
        return (len(texto) * 10, 20)


# ---------- banco de conteúdos ----------

def test_banco_de_conteudos_carrega_e_e_valido(conteudos):
    assert len(conteudos) >= 10
    assert all(conteudo_valido(c) for c in conteudos)


def test_banco_tem_textos_suficientes_por_nivel_e_origem(conteudos):
    for nivel in NIVEIS:
        for origem in ("humano", "ia"):
            qtd = len([c for c in conteudos if c["dificuldade"] == nivel and c["origem"] == origem])
            assert qtd >= RODADAS_POR_NIVEL


def test_conteudo_invalido_e_rejeitado():
    assert not conteudo_valido(conteudo(origem="robô"))
    assert not conteudo_valido(conteudo(dificuldade="impossivel"))
    assert not conteudo_valido({"texto": "sem outros campos"})
    assert not conteudo_valido(conteudo(texto="   "))


# ---------- sorteio das rodadas ----------

def test_sortear_rodadas_metade_humano_metade_ia(conteudos):
    rodadas = sortear_rodadas(conteudos, random.Random(1))
    origens = [r["origem"] for r in rodadas]
    assert len(rodadas) == RODADAS_POR_NIVEL * len(NIVEIS)
    assert origens.count("humano") == origens.count("ia")


def test_sortear_rodadas_segue_ordem_de_dificuldade_e_nao_repete(conteudos):
    for semente in range(20):
        rodadas = sortear_rodadas(conteudos, random.Random(semente))
        niveis = [r["dificuldade"] for r in rodadas]
        assert niveis == [n for n in NIVEIS for _ in range(RODADAS_POR_NIVEL)]
        assert len({r["texto"] for r in rodadas}) == len(rodadas)


def test_sortear_rodadas_sem_textos_suficientes_gera_erro():
    with pytest.raises(ValueError):
        sortear_rodadas([conteudo("humano", "facil")], random.Random(0))


def test_novo_jogo_estado_inicial(conteudos):
    jogo = novo_jogo(conteudos, random.Random(3))
    assert jogo["pontos"] == 0
    assert jogo["vidas"] == VIDAS_INICIAIS
    assert jogo["indice"] == 0
    assert jogo["tempo_restante"] == TEMPO_LIMITE
    assert len(jogo["detector"]) == len(jogo["rodadas"])


# ---------- detector simulado ----------

def test_outra_origem():
    assert outra_origem("humano") == "ia"
    assert outra_origem("ia") == "humano"


def test_detector_retorna_palpite_e_confianca_validos():
    aleatorio = random.Random(0)
    for _ in range(100):
        resultado = simular_detector(conteudo("ia", "medio"), aleatorio)
        assert resultado["palpite"] in ("humano", "ia")
        assert 0 <= resultado["confianca"] <= 100


def test_detector_pode_errar_e_erra_mais_no_dificil():
    aleatorio = random.Random(42)
    def taxa_acerto(nivel):
        acertos = sum(simular_detector(conteudo("ia", nivel), aleatorio)["palpite"] == "ia" for _ in range(2000))
        return acertos / 2000
    facil, dificil = taxa_acerto("facil"), taxa_acerto("dificil")
    assert facil < 1.0          # o detector nunca é perfeito
    assert dificil < facil      # e fica menos confiável em textos difíceis


# ---------- respostas, pontos e vidas ----------

@pytest.mark.parametrize("nivel", NIVEIS)
def test_acerto_soma_pontos_do_nivel(nivel):
    jogo = jogo_controlado("ia", nivel, palpite="ia")
    assert responder(jogo, "ia") is True
    assert jogo["pontos"] == PONTOS_POR_NIVEL[nivel]
    assert jogo["acertos"] == 1
    assert jogo["vidas"] == VIDAS_INICIAIS


def test_erro_tira_uma_vida_e_nao_soma_pontos():
    jogo = jogo_controlado("humano")
    assert responder(jogo, "ia") is False
    assert jogo["vidas"] == VIDAS_INICIAIS - 1
    assert jogo["pontos"] == 0
    assert jogo["acertou"] is False


def test_acertar_contrariando_o_detector_e_contabilizado():
    jogo = jogo_controlado("humano", palpite="ia")
    responder(jogo, "humano")
    assert jogo["desconfiou_e_acertou"] == 1
    assert jogo["enganado_pelo_detector"] == 0


def test_errar_seguindo_o_detector_e_contabilizado():
    jogo = jogo_controlado("humano", palpite="ia")
    responder(jogo, "ia")
    assert jogo["enganado_pelo_detector"] == 1


# ---------- avanço e fim de partida ----------

def test_avancar_continua_quando_ha_rodadas_e_vidas():
    jogo = jogo_controlado(rodadas=3)
    assert avancar(jogo) == JOGANDO
    assert jogo["indice"] == 1


def test_avancar_ultima_rodada_e_vitoria():
    jogo = jogo_controlado(rodadas=1)
    responder(jogo, "humano")
    assert avancar(jogo) == FIM
    assert jogo["motivo_fim"] == VITORIA


def test_perder_todas_as_vidas_encerra_partida():
    jogo = jogo_controlado(rodadas=6)
    for _ in range(VIDAS_INICIAIS):
        responder(jogo, "ia")
        estado = avancar(jogo)
    assert estado == FIM
    assert jogo["vidas"] == 0
    assert jogo["motivo_fim"] == SEM_VIDAS


def test_tempo_diminui_sem_acabar():
    jogo = jogo_controlado()
    assert atualizar_tempo(jogo, 10) is False
    assert jogo["tempo_restante"] == TEMPO_LIMITE - 10


def test_tempo_esgotado_encerra_partida_sem_ficar_negativo():
    jogo = jogo_controlado()
    assert atualizar_tempo(jogo, TEMPO_LIMITE + 5) is True
    assert jogo["tempo_restante"] == 0
    assert jogo["motivo_fim"] == SEM_TEMPO


# ---------- textos e desempenho ----------

def test_formatar_tempo():
    assert formatar_tempo(150) == "2:30"
    assert formatar_tempo(9) == "0:09"
    assert formatar_tempo(-3) == "0:00"


def test_calcular_aproveitamento():
    assert calcular_aproveitamento(3, 6) == 50
    assert calcular_aproveitamento(6, 6) == 100
    assert calcular_aproveitamento(0, 0) == 0


def test_mensagem_desempenho_por_faixa():
    assert mensagem_desempenho(100) == "Investigador(a) exemplar!"
    assert mensagem_desempenho(80) != mensagem_desempenho(20)


def test_reflexao_detector_menciona_quando_foi_enganado():
    jogo = jogo_controlado()
    jogo["enganado_pelo_detector"] = 2
    assert "2 vez(es)" in reflexao_detector(jogo)


def test_digitar_nome_respeita_limite_e_remove_separador():
    assert digitar_nome("Ana", ";B") == "AnaB"
    assert len(digitar_nome("", "x" * 50)) == TAMANHO_MAX_NOME


def test_quebrar_texto_respeita_largura():
    linhas = quebrar_texto("um dois tres quatro cinco", FonteFalsa(), 100)
    assert linhas == ["um dois", "tres", "quatro", "cinco"]
    assert all(len(l) * 10 <= 100 for l in linhas)


# ---------- recorde e ranking (usando pasta temporária) ----------

def test_recorde_inexistente_e_zero(tmp_path):
    assert carregar_recorde(tmp_path / "recorde.txt") == 0


def test_salvar_recorde_so_quando_maior(tmp_path):
    caminho = tmp_path / "recorde.txt"
    assert salvar_recorde(caminho, 50) is True
    assert salvar_recorde(caminho, 30) is False
    assert carregar_recorde(caminho) == 50


def test_ranking_salva_e_carrega_ordenado(tmp_path):
    caminho = tmp_path / "ranking.txt"
    salvar_no_ranking(caminho, "Ana", 40)
    salvar_no_ranking(caminho, "Bia", 100)
    salvar_no_ranking(caminho, "", 70)
    assert carregar_ranking(caminho) == [("Bia", 100), ("Anônimo", 70), ("Ana", 40)]


def test_ranking_ignora_linhas_invalidas(tmp_path):
    caminho = tmp_path / "ranking.txt"
    caminho.write_text("Ana;40\nlinha quebrada\nBia;abc\n\n", encoding="utf-8")
    assert carregar_ranking(caminho) == [("Ana", 40)]


def test_ler_linha_ranking_e_limpar_nome():
    assert ler_linha_ranking("Rafa;85\n") == ("Rafa", 85)
    assert ler_linha_ranking("sem pontos") is None
    assert limpar_nome("  Ra;fa ") == "Rafa"

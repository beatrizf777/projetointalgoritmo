# Real or AI?

Projeto final da disciplina de Introdução a Algoritmos, desenvolvido com Python e Pygame a partir do template oficial da disciplina ([IntroAlgs_pygame_template](https://github.com/ICEI-PUC-Minas-PPL-CDIA/IntroAlgs_pygame_template)).

**Tema:** Inteligência Artificial no Cotidiano: Aplicações e Uso Responsável — recorte: *conteúdos reais e artificiais* e *confiabilidade das ferramentas de detecção de IA*.

## Integrantes do grupo

- Beatriz Carvalho
- Rafael Duarte

## Descrição do jogo

O Real or AI? é um jogo educativo de investigação. O jogador assume o papel de um(a) investigador(a) digital e, a cada rodada, lê um texto e decide se ele foi escrito por um **Humano** ou por uma **Inteligência Artificial**.

Para ajudar (ou atrapalhar), um **detector automático de IA simulado** mostra um palpite com uma porcentagem de "certeza". Esse detector **erra de propósito** em parte das vezes — e erra mais nos textos difíceis — mesmo exibindo alta confiança. Depois de cada resposta, o jogo revela a origem real, diz se o detector acertou e explica quais pistas o texto tinha e por que elas **não são prova definitiva** de autoria.

### Como o tema afeta a jogabilidade

- **Regra central:** classificar a origem do texto é a mecânica principal; acertar dá pontos, errar custa vidas.
- **Confiabilidade:** o detector simulado acerta 80% no nível fácil, 60% no médio e só 40% no difícil. A porcentagem exibida é sorteada independentemente do acerto, mostrando que "certeza alta" não significa resultado correto.
- **Análise crítica:** o resumo final informa quantas vezes o jogador seguiu o detector e errou, e quantas vezes o contrariou e acertou, reforçando que resultados automáticos precisam de revisão humana.
- **Limites da detecção:** na fase difícil, o feedback destaca que a linguagem, sozinha, não permite confirmar a autoria.

## Regras do jogo

- A partida tem **6 rodadas**: 2 fáceis, 2 médias e 2 difíceis, sempre 3 textos humanos e 3 de IA em ordem aleatória.
- Os textos são sorteados de um banco de conteúdos lido do arquivo `data/conteudos.json`.
- Acertos valem **+15** (fácil), **+35** (médio) e **+50** (difícil) pontos.
- Cada erro tira **1 das 3 vidas**.
- Há um **cronômetro de 2:30** para a partida inteira. Ele só corre enquanto o jogador analisa um texto e fica pausado na tela de explicação, para incentivar a leitura do feedback.
- **Vitória:** responder as 6 rodadas com pelo menos uma vida e tempo restante.
- **Derrota:** perder as 3 vidas ou deixar o tempo acabar.
- Ao final, aparece um resumo (pontuação, acertos, aproveitamento, vidas e tempo restantes) e o jogador digita seu nome para entrar no **ranking**. O **recorde** é salvo em arquivo e mostrado no menu.

## Controles

| Tecla / ação | Função |
|---|---|
| Mouse (clique nos botões) | Responder "Humano" ou "Inteligência Artificial" |
| `1` / `2` | Responder "Humano" / "Inteligência Artificial" pelo teclado |
| `ENTER` | Começar, continuar após a explicação, salvar o nome no ranking, jogar de novo |
| Digitação + `BACKSPACE` | Escrever/apagar o nome na tela final |
| `ESC` | Voltar ao menu (no menu, sair do jogo) |

## Como executar o projeto

Requer Python 3.10 ou superior.

```bash
git clone https://github.com/beatrizf777/projetointalgoritmo.git
cd projetointalgoritmo
pip install -r requirements.txt
python main.py
```

## Como executar os testes

```bash
python -m pytest
```

Os testes estão em `tests/test_logica.py` e cobrem: validação e carregamento do banco de conteúdos, sorteio das rodadas (equilíbrio humano/IA, ordem de dificuldade, sem repetição), detector simulado, pontuação, vidas, cronômetro, condições de vitória/derrota, formatação de textos e leitura/gravação de recorde e ranking (usando pasta temporária, sem alterar os arquivos reais).

## Estrutura do projeto

```
main.py               ponto de entrada (chama src.jogo.rodar)
src/
  config.py           constantes: tela, cores, regras, pontuação, estados, caminhos dos arquivos
  funcoes.py          regras do jogo (sorteio, detector, respostas, vidas, tempo, desempenho)
  telas.py            desenho de cada tela (menu, análise, feedback, fim) e do HUD
  dados.py            leitura/gravação de arquivos (conteúdos, recorde e ranking)
  jogo.py             loop principal: eventos de teclado/mouse, cronômetro e troca de estados
  sprites.py          utilitário do template para recortar spritesheets (não usado nesta versão)
data/
  conteudos.json      banco de textos (texto, origem, dificuldade, explicação)
  recorde.txt         melhor pontuação
  ranking.txt         uma linha por partida: nome;pontos
tests/test_logica.py  testes com pytest
docs/proposta.MD      proposta do grupo (com as atualizações da entrega final)
```

### Conceitos da disciplina utilizados

- **Variáveis, entrada e saída:** teclado, mouse e digitação do nome; textos e indicadores na tela.
- **Condicionais e laços:** loop principal, máquina de estados (`menu`, `jogando`, `feedback`, `fim`), regras de acerto/erro.
- **Listas, dicionários e tuplas:** banco de conteúdos (lista de dicionários), estado da partida (dicionário), ranking (lista de tuplas `(nome, pontos)`).
- **Funções e modularização:** código dividido em módulos com responsabilidades separadas; lógica separada do desenho para poder ser testada.
- **Arquivos:** leitura do banco em JSON; leitura e gravação de recorde e ranking em `.txt`.
- **Documentação e testes:** docstrings nas funções e 32 testes automatizados com pytest.

### Como adicionar novos textos

Basta acrescentar um item em `data/conteudos.json`:

```json
{
    "texto": "Texto a ser analisado.",
    "origem": "humano",
    "dificuldade": "medio",
    "explicacao": "Por que este texto parece (ou não) humano, e por que isso não é prova."
}
```

`origem` deve ser `humano` ou `ia`; `dificuldade` deve ser `facil`, `medio` ou `dificil`. Itens com campos faltando ou inválidos são ignorados. Cada combinação de nível e origem precisa de pelo menos 2 textos.

## Como o template da disciplina foi utilizado

O projeto partiu do template oficial e manteve sua estrutura de pastas (`src/`, `data/`, `assets/`, `docs/`, `tests/`) e o ponto de entrada `main.py`. Os módulos `config.py`, `funcoes.py`, `dados.py` e `jogo.py` foram reescritos para as regras do jogo. `dados.py` cumpre o papel previsto no template (leitura e gravação de recorde e ranking) e também carrega o banco de textos. Foi criado o módulo `telas.py` para separar o desenho da lógica, e `data/recorde.txt` e `data/ranking.txt`, previstos no template, são usados para salvar o placar. `sprites.py` foi mantido, mas não é usado, porque a interface é desenhada só com formas e textos.

## Principais desafios encontrados

- Organizar a troca entre as telas (menu, análise, feedback e fim) dentro de um único loop.
- Controlar o cronômetro com o tempo real entre quadros e pausá-lo na tela de explicação.
- Sortear as rodadas mantendo o equilíbrio entre textos humanos e de IA e a ordem de dificuldade.
- Quebrar textos longos em várias linhas para caberem na tela.
- Separar a lógica do desenho para conseguir testar as regras com pytest.

## Recursos externos e créditos

- **Pygame** (https://www.pygame.org) — biblioteca de jogos, licença LGPL.
- **Fonte padrão do Pygame** (`freesansbold.ttf`, carregada com `pygame.font.SysFont(None, ...)`) — distribuída junto com o Pygame (GNU FreeFont, licença GPL com exceção para fontes). Nenhum arquivo de fonte foi adicionado ao repositório.
- **pytest** (https://pytest.org) — framework de testes, licença MIT.
- **Template da disciplina** — estrutura de pastas, `main.py` e `src/sprites.py`.
- Não foram usadas imagens nem sons externos; toda a interface é desenhada com formas e textos do Pygame.
- **Banco de textos:** textos e explicações elaborados pelo grupo para fins educativos.
- **Uso de ferramentas de IA no desenvolvimento:** o grupo utilizou um assistente de IA (Claude) como apoio na organização do código, nos testes e na documentação. Todo o conteúdo foi revisado pelo grupo, que é capaz de explicar o funcionamento de cada parte.

# Código-fonte (`src`)

Esta pasta contém os módulos principais do jogo.

## Arquivos

- `jogo.py`: loop principal, eventos de teclado/mouse, cronômetro e troca de estados.
- `config.py`: constantes globais (tela, cores, regras, pontuação, estados e caminhos dos arquivos).
- `funcoes.py`: regras e lógica do jogo, sem desenho (sorteio das rodadas, detector simulado, respostas, vidas, tempo, desempenho).
- `telas.py`: desenho de cada tela (menu, análise, feedback e fim) e do HUD.
- `dados.py`: leitura e gravação de dados (banco de conteúdos, recorde e ranking).
- `sprites.py`: carregamento e recorte de spritesheet (do template; não usado nesta versão).

## Organização

A lógica (`funcoes.py`, `dados.py`) foi separada do desenho (`telas.py`) para que as regras possam ser testadas com `pytest` sem abrir uma janela do Pygame.

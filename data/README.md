# Dados

Esta pasta guarda os arquivos lidos e gravados pelo jogo.

## Arquivos

- `conteudos.json`: banco de textos do jogo. Cada item tem `texto`, `origem` (`humano` ou `ia`), `dificuldade` (`facil`, `medio` ou `dificil`) e `explicacao`.
- `recorde.txt`: melhor pontuação registrada (um número inteiro).
- `ranking.txt`: uma linha por partida salva, no formato `nome;pontos`.

## Observação

Evite versionar dados pessoais reais dos jogadores. Para zerar o ranking e o recorde, basta esvaziar `ranking.txt` e `recorde.txt`.

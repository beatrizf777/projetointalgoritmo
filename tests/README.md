# Testes

Esta pasta contém os testes automatizados do projeto.

## Arquivos

- `test_logica.py`: valida as regras de `src/funcoes.py` (sorteio, detector, pontuação, vidas, tempo, fim de partida), a leitura/gravação de `src/dados.py` (conteúdos, recorde, ranking) e a quebra de texto de `src/telas.py`.

## Como executar

```bash
python -m pytest
```

Os testes de recorde e ranking usam a pasta temporária do pytest (`tmp_path`), então não alteram os arquivos reais de `data/`.

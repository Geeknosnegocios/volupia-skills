# Gerador de estáticos (modelo)

Exemplo pronto com a **Marca Exemplo**: marca, produto e textos fictícios. As 8 peças (4 × 4:5 e 9:16) passam nas 9 regras do verificador. Use como ponto de partida para um cliente real.

## Como adaptar a um cliente

1. Copie esta pasta para `<pasta do cliente>/Criativos/<data>_rodada-<N>/_fonte/` (fora deste repositório: dado de cliente não entra aqui).
2. Troque `produto.png` pela foto real do produto (PNG com fundo transparente, em alta) e os logos: `logo.png` vai na caixa branca (fundo na cor principal), `logo_branca.png` vai na caixa colorida (fundo claro).
3. No `build.py`, troque:
   - `PAL`: as cores do design system do cliente;
   - `FORBIDDEN`: os termos proibidos do cliente;
   - `FOTO`, `PROD`, `MARCA`, `MARCA_DAGUA`, `SLOGAN`, `CTA`;
   - `PIECES`: uma entrada por peça do brief (kicker, título ou número, checklist, foto).
4. Rode `python -I build.py` (ou `python -I build.py P1 P2` para só algumas peças).
5. Confira o `QA.md` e o `_contato.jpg` na pasta de cima.

Precisa de Python 3 com `pillow` e `numpy` e do Microsoft Edge no caminho padrão.

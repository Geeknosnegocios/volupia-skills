---
name: volupia-criativos-estaticos
description: Procedimento da Volúpia para criar criativos estáticos de anúncio (Meta e Google) do dado ao anúncio no ar. Use quando o gestor pedir para criar, variar, verificar ou subir estáticos de um cliente, montar o design system dos criativos, ler o projeto no xFlow para briefing, fazer o ranking de criativos ou a leitura semanal de uma rodada.
---

# Criativos estáticos · Volúpia

Uma rodada por semana, em 8 etapas. A etapa 0 é feita uma vez por cliente; as etapas 1 a 7 se repetem.
O PDF com prints e o fluxo completo está em `docs/PROCEDIMENTO-Criativos-Estaticos_v1.pdf` do repositório.

## Regras que não mudam

- Nada é publicado, pausado ou alterado na Meta, no Google ou no xFlow sem o OK do gestor. Ler e diagnosticar não precisa de OK.
- Nunca pedir, digitar, mostrar ou salvar senha, token ou chave. A chave do xFlow fica numa variável do Windows.
- Separar sempre fato (com fonte), hipótese e pendência.
- Na arte só entra fato confirmado (ficha técnica, site ou mensagem do cliente com data). Nada de preço, promoção, prazo, "melhor", "único", "líder" sem o cliente pedir por escrito.
- O produto é sempre a foto real em alta. A IA de imagem nunca desenha o equipamento nem escreve texto ou logo.
- Não citar outros clientes da Volúpia em material de cliente.
- Mensagens de WhatsApp: entregar em bloco de código, curtas, sem negrito no grupo.

## Etapa 0 · Base do cliente (uma vez)

0.1 **Ler o xFlow** pelo MCP do projeto (chave só leitura; ver `docs/PROCEDIMENTO-Conectar-IA-ao-xFlow.pdf`).
Trazer empresa, produtos, ICP e persona, dores, tarefas com descrição e memória do Fred.AI.
Salvar em `<pasta do cliente>/XFLOW-LEITURA-<data>.md` e listar à parte toda restrição do cliente.

0.2 **Design system dos criativos.** No Claude, usar a skill `design-system` (plugin "design"). Em qualquer IA, entregar:
- Tokens: até 6 cores com contraste WCAG medido (texto comum 4,5:1, grande 3:1), fonte e pesos, 7 tamanhos para a peça de 1080 px, grade de 8 px, margem 64 px, raios.
- Componentes com fazer e não fazer: logo (variantes por fundo), título, número de destaque, rótulo do produto, checklist, botão, barra de assinatura, selo.
- 3 ou 4 modelos de anúncio em 4:5 (1080×1350) e 9:16 (1080×1920), com área segura do 9:16 (250 px em cima, 340 px embaixo).
- Fatos confirmados, a confirmar e proibidos.
- Auditoria das peças atuais contra essas regras.
Saída: PDF A4 conferido página por página, em `Criativos/<data>_design-system/`.

0.3 **Ativos.** Logo em vetor (SVG), fotos oficiais em alta (fundo transparente se houver, tela do equipamento acesa), posts de referência. Tudo fica na **Biblioteca do xFlow** (Empresas › cliente › Biblioteca), que substitui o Google Drive; leia de lá pelo MCP. Cópia local de trabalho em `Ativos_Marca/`.

## Etapa 1 · Dados

Ranking dos anúncios dos últimos 30 dias pela API da Meta, agrupando pela mesma imagem ou vídeo:
gasto, resultados **por clique** (compra ou lead), custo por resultado de clique, dias com resultado, frequência.
Marcar o vencedor; os que gastaram 2,5× o custo de referência sem resultado; os com frequência acima de 4.
Desempate por custo por resultado de clique e dias com venda, nunca por CTR. Não mudar nada nas campanhas.

## Etapa 2 · Brief

- Até 3 peças por rodada: variações do vencedor (mesma foto, mensagem diferente). Conceito novo só com verba de teste sobrando.
- Por peça: ID (ex.: R3-V1), modelo, kicker, título, checklist (até 4), fonte de cada fato, termo proibido evitado. Até 20 palavras na arte, fora o checklist.
- Registrar na planilha de controle (ID, data, modelo, tema, fato e fonte, status, ID do anúncio, gasto, resultados).
- No xFlow: projeto → Atividades → Adicionar → **Criativo**. Título `Criativos rodada <N> | <CLIENTE> | <Mês> | TP`; datas de início, entrega e esforço são obrigatórias; na descrição use "•" e não "- ".

## Etapa 3 · Produção

- **Cenário (opcional):** skill `gpt-image2-ratos` (ChatGPT do plano, 1 a 3 min por imagem). Só fundo ou ambiente: sem pessoas, sem equipamentos, sem texto, sem logos.
- **Peça:** gerador HTML → PNG. Modelo em `templates/gerador-exemplo/build.py`: troque `PIECES`, `PAL`, fotos e logos pelos do cliente.
  - Foto reduzida para o tamanho exato em que aparece (Lanczos). Nunca ampliada.
  - Renderizar em 2x (mestre) e reduzir para 1080.
  - Saída: `Criativos/<data>_rodada-<N>/` com PNG 4:5 e 9:16, `QA.md`, `_contato.jpg` e `_fonte/`.

## Etapa 4 · Verificação

O verificador (no `build.py`) testa e só libera a peça que passa em tudo:
1. Fonte certa, peso até 600 (700 só no número grande), texto ≥ 26 px, até 3 tamanhos.
2. Até 20 palavras na arte; checklist até 4 itens.
3. Nenhum termo proibido.
4. Só as cores do design system.
5. Margem de 64 px e área segura do 9:16.
6. Nada sobreposto (logo, título, produto, rótulo, checklist, rodapé). Exceção registrada no QA.md quando a foto é fundo (modelo de cena).
7. Logo ≥ 190 px; foto nunca ampliada.
8. Nitidez do produto ≥ 85% da foto original no mesmo tamanho.
9. Tamanho final exato.
Depois: abrir cada peça em 100% e no celular, ler o texto procurando fato sem fonte e olhar a folha de contato.

## Etapa 5 · Aprovação

Primeiro o Andrey, depois o cliente no grupo (mensagem curta, sem prometer resultado, terminando em "Posso subir?").
Registrar o OK no histórico da tarefa Criativo do xFlow e anexar a folha de contato. Mudança pedida → volta à etapa 3 e ao verificador.

## Etapa 6 · Subida na Meta (o gestor faz)

- Nome `<ID> | <tema> | <conjunto>`; 4:5 e 9:16 no mesmo anúncio (marcar a 4:5 e clicar na 9:16 como versão vertical).
- Desmarcar "anúncios com vários anunciantes"; desligar aprimoramentos, geração de imagem por IA, "Resumos do site", mídia relacionada e "Otimizar destino".
- Conjunto de teste dentro da mesma campanha; sem Audience Network e sem Status do WhatsApp; in-stream fora se a peça for vertical.
- UTM: `utm_source=meta&utm_medium=paid_social&utm_campaign=<campanha>&utm_content=<ID>`.
- Conferir e publicar marcando só os itens novos; conferir a prévia de cada posicionamento.

## Etapa 7 · Leitura (7 dias depois)

- Custo ≤ referência com resultado por clique → manter e virar base da próxima rodada.
- 2,5× a referência sem resultado → propor pausa (o gestor aprova).
- Frequência acima de 4 → variação nova do mesmo conceito.
- Menos de 7 dias ou pouco gasto → esperar.
- Escala em degraus: +20% a cada 2 dias com o custo de 3 dias dentro da meta; freio quando passar 1,5× da meta.
- Registrar no xFlow uma tarefa **Otimização** com os números e a decisão.

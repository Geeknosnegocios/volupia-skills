# Volúpia · skills da empresa

Repositório público com as skills e os procedimentos que a equipe da Volúpia usa no Claude, no Codex e no Antigravity.

**Regra:** dado de cliente nunca entra aqui (nome, verba, print, foto ou fato). Isso fica no xFlow e nas pastas da Volúpia. Os exemplos usam a Marca Exemplo, fictícia.

## Catálogo

| Skill | Para quem | O que faz |
|---|---|---|
| `volupia-criativos-estaticos` | Gestores de tráfego | Procedimento de criativos estáticos do dado ao anúncio: xFlow, design system, ranking, brief, produção, verificação, aprovação, subida e leitura |

Para incluir uma skill nova: crie `skills/<nome>/SKILL.md` (com `name` e `description` no topo), acrescente uma linha nesta tabela e avise a equipe para rodar o instalador de novo.

## Dependências externas (não ficam neste repositório)

| O quê | Quando precisa | Como instalar |
|---|---|---|
| Plugin **design** (Anthropic), skill `design-system` | Etapa 0.2 dos criativos, só no Claude | No Claude, instalar o plugin "design" da Anthropic |
| `gpt-image2-ratos` | Cenários pelo ChatGPT (opcional) | `install.ps1 -ComImagemChatGPT` (repositório público de terceiro) |
| Conector do xFlow | Ler os projetos no xFlow | `docs/001rev1_PROCEDIMENTO-Conectar-IA-ao-xFlow.pdf` |

## Instalar

Siga `docs/003rev1_PROCEDIMENTO-Instalar-Skills-Volupia.pdf`. Resumo:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

| IA | Pasta onde a skill fica |
|---|---|
| Claude (app e Claude Code) | `%USERPROFILE%\.claude\skills\` |
| Codex | `%USERPROFILE%\.codex\skills\` |
| Antigravity | `%USERPROFILE%\.gemini\antigravity\skills\` |

Atualizar: baixe a versão nova e rode o instalador de novo. Remover: `install.ps1 -Desinstalar`.

## Documentos

Numeração e revisões em `CONTROLE-DE-PROCEDIMENTOS.md`. Catálogo de skills em `CATALOGO-SKILLS.md`.


- `docs/003rev1_PROCEDIMENTO-Instalar-Skills-Volupia.pdf`
- `docs/001rev1_PROCEDIMENTO-Conectar-IA-ao-xFlow.pdf`
- `docs/002rev1_PROCEDIMENTO-Criativos-Estaticos.pdf`

## Status

Testado no Claude (Windows) em 04/12/2026. Codex e Antigravity usam o mesmo formato (`SKILL.md`), mas ainda não foram testados: avise o Andrey se algo não funcionar.

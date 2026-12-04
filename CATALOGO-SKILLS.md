# Catálogo de skills da Volúpia

Levantamento de 04/12/2026, feito sobre:
- **Conversas do Claude:** chamadas reais de skill nas conversas da Volúpia, identificadas pela pasta e pelo primeiro pedido.
- **Conversas do Codex:** 215 sessões de clientes da Volúpia.
- **Documentos:** documentos da pasta Volupia e do OpenBot.
- **Avaliação de skills de 01/10/2026:** a que foi feita no Codex.

"Uso" = evidência de uso em processo da Volúpia. Skills que só aparecem no catálogo padrão das ferramentas não contam.

## Mapa por processo

| Processo da Volúpia | Skills usadas | Evidência |
|---|---|---|
| Memória e passagem de trabalho (todas as frentes) | `ai-memory-retrieval`, `ai-memory-durable-pages`, `ai-memory-handoff`, `ai-memory-messaging` | Mais chamadas nas conversas de clientes; instaladas no projeto Volupia |
| Base de conhecimento (RAG) | `volupia-knowledge-intake`, `youtube-transcript`, `watch` | Conversas de clientes; avaliação de 01/10 |
| Tráfego Meta e Google (diagnóstico, testes) | `meta-geek`, `ads-meta`, `ads-test`, `ads`, `analytics`, `meta-ads-ratos` | Conversas de clientes (Claude e Codex) |
| Concorrentes e biblioteca de anúncios | `espiar-ads-ratos` | Estudo de mercados de 30/09 |
| Tracking (pixel, GTM, servidor) | `tracking-geek-install`, `ads-server-side-tracking` | Playbook de tracking do OpenBot |
| Criativos estáticos | `volupia-criativos-estaticos`, `design-system` (plugin design), `gpt-image2-ratos`, `impeccable`, `ad-creative` | Projetos de clientes (dez/2026) |
| Copy, oferta, lançamento e WhatsApp | `meteoric-god-mode`, `schwartz-copy`, `ogilvy-copy`, `copywriting`, `offers`, `marketing-psychology` | Regra do AGENTS.md (lançamento, oferta, copy, funil, WhatsApp); avaliação de 01/10 |
| Relatórios e documentos para cliente | `pdf`, `docs`, `pptx`, `xlsx` (Anthropic), `artifact-capabilities` | Relatórios e painéis de clientes |
| Vídeo e motion | `hyperframes`, `geek-video-pipeline`, `editar` | Reels de clientes; tutorial interno |
| Desenvolvimento interno (sites, painéis, automações) | `superpowers:*`, `swe-loop`, `supabase` | Uso do Andrey; não é para gestores |

## Recomendação para o repositório da empresa

| Nível | Skill | Por quê | Como distribuir |
|---|---|---|---|
| **Essencial gestor** | `volupia-criativos-estaticos` | Procedimento oficial de criativos | Neste repositório |
| **Essencial gestor** | `design-system` | Etapa 0.2 no Claude | Plugin "design" da Anthropic (instalar da fonte) |
| **Recomendada** | `gpt-image2-ratos` | Cenários pelo ChatGPT | `install.ps1 -ComImagemChatGPT` (repositório público do autor) |
| **Recomendada** | `meteoric-god-mode` | Auditoria de funil, oferta e WhatsApp | Confirmar origem e licença antes de copiar |
| **Recomendada** | `ads`, `analytics`, `ad-creative`, `marketing-psychology` | Diagnóstico de mídia, medição e ideias de criativo | Instalar da fonte (coreyhaines31/marketingskills); conferir licença |
| **Recomendada** | `schwartz-copy`, `ogilvy-copy` | Copy de resposta direta | Confirmar origem e licença |
| **Interna (Andrey)** | `ai-memory-*`, `volupia-knowledge-intake` | Dependem do servidor ai-memory e do RAG local | Não distribuir agora |
| **Interna (Andrey)** | `meta-geek`, `meta-ads-ratos`, `tracking-geek-install` | Exigem token da Meta e acesso técnico | Distribuir só com processo de acesso definido |
| **Não distribuir** | `superpowers:*`, `swe-loop`, `supabase`, vídeo | Desenvolvimento e conteúdo do Geek | — |

## Próximas skills da Volúpia (candidatas, a partir do Playbook)

Cada uma viraria um procedimento numerado no controle (`CONTROLE-DE-PROCEDIMENTOS.md`):
- `volupia-onboarding-cliente`: fase 0 do Playbook (acessos, IDs, xFlow).
- `volupia-auditoria-conta`: fase 1 (diagnóstico Meta, Google e site).
- `volupia-tracking`: fase 2 (_fbc, eventos, servidor, conferência).
- `volupia-leitura-semanal`: fase 7 (leitura, decisão, escala).
- `volupia-mensagem-cliente`: fase 8 (pedido de OK, padrão de WhatsApp).

## Regra para entrar no repositório

Só entra skill escrita pela Volúpia ou com licença que permita redistribuir. Skill de terceiro é instalada da fonte original, com o link aqui no catálogo.

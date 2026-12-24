---
name: frontend-design
description: Create distinctive, production-grade interfaces (HUDs, menus, panels, pages, web apps in React, Vue or Tailwind) without the generic AI look. Use when building or restyling any UI component, screen or page, or when the user says a design looks generic, "cara de IA" or unpolished. For FiveM NUI, use together with fivem-nui.
---

# Design de interface com acabamento humano

Se houver Figma ou referência visual, ela manda: copie com fidelidade e ignore as preferências abaixo. Elas valem quando o design está em aberto.

## Antes de codar
1. **Escolha um arquétipo** e siga até o fim:
   - *Tático / HUD*: linhas de 1px, um acento forte (verde fósforo, ciano, âmbar), números em monoespaçada;
   - *Utilitário*: cantos retos, bordas contrastantes, dados em primeiro plano;
   - *Suíço*: grid assimétrico, título pesado contra legenda leve, monocromático;
   - *Editorial*: tipografia display expressiva, respiro intencional.
2. **Feche a paleta em 3 papéis**: base neutra (ex.: `#09090b`), superfície (`#18181b`, bordas `rgba(255,255,255,0.08)`) e **um** acento. Cor extra só com significado (vida, alerta).
3. **Defina a hierarquia**: qual é o único elemento que se vê primeiro?

## O que denuncia interface de IA
| Clichê | No lugar |
|---|---|
| Painel escuro translúcido com blur, borda clara e sombra inflada em tudo | fundo sólido ou `rgba` com motivo |
| Ícone dentro de quadradinho colorido em todo card | ícone inline com o título, ou nenhum |
| Pílula com bolinha verde pulsando | só quando existe conexão ao vivo de verdade |
| Gradiente roxo-azul e halo desfocado | a paleta fechada do passo 2 |
| Três cards idênticos lado a lado | um principal maior, secundários em lista ou tabela |
| Card dentro de card com `rounded-2xl` | divisor de 1px, mudança de tom ou espaço; raio de 4 a 6px |
| `p-8` e `gap-6` em ferramenta, HUD ou inventário | densidade: métricas compactas, números tabulares |

## Acabamento
Entregue peça pronta, não rascunho: o modelo tende a fazer visual simples quando ninguém pede mais. Cubra os estados (hover, foco, vazio, carregando, erro, desabilitado), alinhe números em `tabular-nums` e dê uma transição curta (120 a 200 ms) ao que responde ao jogador.

Depois **renderize e olhe**: abra no browser, veja no tamanho real, corrija o que estiver pior e olhe de novo. Duas rodadas bastam. Diga o que não conseguiu conferir.

## Jogo e HUD (FiveM)
- O jogador lê em movimento, em 100 ms: corte enfeite que dispute atenção com o jogo.
- O fundo muda o tempo todo (céu claro, túnel): garanta contraste com `rgba(10,10,12,0.85)` e `textShadow` nas métricas.
- Unidades, blur, opacidade e sombra têm limites do CEF: siga a skill `fivem-nui`.

Animação com anime.js: [references/animejs.md](references/animejs.md) (a sintaxe antiga v3 quebra).

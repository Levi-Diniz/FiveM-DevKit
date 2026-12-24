---
name: fivem-nui
description: Build and fix FiveM NUI interfaces (React, Vue, jQuery, vanilla) that work in the game's CEF browser - NUI message contracts with Lua, vh/vw units, Tailwind and CSS limits, Figma fidelity. Use when creating or editing any UI of a FiveM resource (HUD, menu, inventory, garage, web/ or nui/ folder), or when an element shows black, fully opaque, invisible or drops FPS only in game.
---

# NUI para FiveM

## Antes de escrever
Veja o que o projeto já usa e siga: `package.json` (React, Vue), `src/hooks` (boilerplate), jQuery no `index.html`, e a unidade dos CSS existentes (`vh` ou `vw`). Só pergunte se não houver nada para copiar.

## Contrato com o Lua

| Base | Receber | Enviar |
|---|---|---|
| Boilerplate Levi-Diniz (`hooks/observe.ts`, `hooks/post.ts`) | `Observe("acao", (data) => {})` | `Post.create("acao", data, mock)`; visibilidade com `useVisibility()` |
| Vue, React sem boilerplate, vanilla | `window.addEventListener("message", ({ data: { action, data } }) => {})` | ``fetch(`https://${GetParentResourceName()}/acao`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })`` |
| jQuery | igual | ``$.post(`https://${GetParentResourceName()}/acao`, JSON.stringify(data))`` |

Todo `RegisterNUICallback` precisa responder com `cb(...)`, senão a chamada fica pendurada. Array do Lua chega no JS começando em 0.

## Limites do CEF
O navegador do jogo renderiza fora da tela e não enxerga o mundo 3D atrás da UI. O que funciona no Chrome pode falhar só no jogo:

| Não use | O que acontece | Use |
|---|---|---|
| `backdrop-filter`, `backdrop-blur-*`, mesmo que esteja no Figma | não borra o jogo, derruba FPS, deixa caixa preta | fundo `rgba(...)`; se precisar borrar o jogo, no client Lua: `SetTimecycleModifier("hud_def_blur")` + `SetTimecycleModifierStrength(1.0)` |
| opacidade com barra: `bg-black/65`, `border-white/5` | cor sólida ou invisível | `style={{ backgroundColor: "rgba(0,0,0,0.65)" }}`, `bg-[rgba(0,0,0,0.65)]` ou `bg-[#000000a6]` |
| cor nomeada do Tailwind: `bg-emerald-400` | falha com frequência | hex: `bg-[#34d399]` |
| `shadow-[0_8px_32px_...]` | não compila ou não aparece | `style={{ boxShadow: "0 8px 32px rgba(0,0,0,0.6)" }}` |
| `color-scheme: dark` (Radix, shadcn) | tela preta | `:root { color-scheme: normal !important; }` |
| `px` em layout | quebra fora de 1080p | `vh`/`vw` |

**Unidades** (base 1920×1080): `vh = px / 1080 * 100`, `vw = px / 1920 * 100`. Em geral `vh` para tudo; `vw` na largura só se o projeto já esticar na horizontal. Vale também para borda e deslocamento pequeno (2px = `0.185vh`).

## Figma
- Cores, tamanhos, margens, ícones e estados ativos iguais ao design. Não troque ícone por biblioteca nem imagem por outra da internet: extraia do Figma ou peça o arquivo.
- Baixe cada asset para `src/assets/` com nome que diga o que é. URL `http://localhost:3845/...` do plugin morre quando o Figma fecha.
- Ícone pequeno e interativo: componente em `Icons.tsx` com `currentColor`. Ilustração, logo ou vetor pesado: arquivo em `/assets`.
- Várias telas da mesma função (ex.: categorias da garagem) são **um** componente com estado, não uma cópia por tela.

## Conferir
Rode o build uma vez no fim e procure sintaxe proibida no CSS gerado: `grep -o "rgb([^)]*/[^)]*)" dist/assets/*.css` deve vir vazio. O que só dá para ver em jogo (foco, cursor, `SetNuiFocus`, FPS) você lista como pendente. Roteiro de teste: skill `nui-qa`. Visual sem Figma: skill `frontend-design`.

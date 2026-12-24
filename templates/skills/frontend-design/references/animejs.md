# Anime.js (v4 e v5)

Conferido nos tipos do pacote 5.1.0. A sintaxe v3 (`import anime from "animejs"`, `anime({ targets })`) não funciona mais. Veja a versão instalada em `package.json` antes de escrever.

```js
import { animate, createTimeline, stagger, onScroll, svg, utils, engine } from "animejs";

engine.timeUnit = "s";   // uma vez só, na entrada do app (o padrão é ms)
animate(".card", { opacity: [0, 1], y: [20, 0], duration: 0.4, ease: "outQuad", delay: stagger(0.05) });
```

| v3 | v4 / v5 |
|---|---|
| `anime({ targets: el, ... })` | `animate(el, { ... })` |
| `anime.timeline()` | `createTimeline({ defaults: { duration: 0.5 } })` |
| `easing: "easeOutQuad"` | `ease: "outQuad"` |
| `translateX: { value: 250 }` | `x: { to: 250 }` |
| `direction: "alternate"` / `"reverse"` | `alternate: true` / `reversed: true` |
| `update`, `complete`, `begin` | `onUpdate`, `onComplete`, `onBegin` |
| `anime.set/get/remove/random` | `utils.set/get/remove/random` |
| `anime.setDashoffset` | `svg.createDrawable(".path")` com `draw: "0 1"` |

- Posição na timeline: `"<"` = **fim** do item anterior, `"<<"` = **início** do anterior, `"+=0.2"` = 0,2 depois do fim da timeline.
- Rolagem: `animate(el, { x: 250, autoplay: onScroll({ target: el }) })`.
- SVG: `svg.morphTo("#outro")` em `d`; `svg.createMotionPath("#trilha")` devolve `translateX`, `translateY` e `rotate`.
- Em HUD de FiveM, anime só `transform` e `opacity`: animar `left`, `width` ou `box-shadow` custa FPS no CEF.

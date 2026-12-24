---
name: project-readme
description: Write or update a project README from the real codebase, with stack, features, NUI events or API payloads, design tokens and run commands taken from the code. Use when the user asks to create, generate, document or update a README.
---

# README a partir do código

Leia o projeto antes de escrever. Tudo no README precisa existir no código: se não achou, não entra.

## O que extrair
- **Stack**: `package.json` (ou `fxmanifest.lua`, `go.mod`, `requirements.txt`) e o papel de cada peça **neste** projeto.
- **Telas e fluxos**: o que abre, por qual comando, evento ou rota, o que o usuário faz e o que é disparado.
- **Contratos**: em FiveM, cada `SendNUIMessage`/`Observe()` e `RegisterNUICallback`/`Post.create()` com o payload real; em API, endpoints com entrada e saída.
- **Tokens**: cores, fontes e transições copiadas do CSS ou Tailwind.
- **Comandos**: só os que existem em `scripts`.
- **Autor**: `package.json`, README atual ou git log.

## Estrutura
Use as seções que se aplicam, nesta ordem, e omita as outras:

1. `# Nome` + 1 a 3 frases: o que é, para quem, com qual stack.
2. `## 🚀 Technologies` — `**Tech**: papel no projeto`.
3. `## ✨ Features` — uma por item, com nome de campo ou evento quando ajudar.
4. `## 📡 Communication System` — eventos separados em Lua → NUI e NUI → Lua (ou endpoints), cada um com exemplo JSON válido para copiar:
   ```json
   { "action": "openGarage", "data": { "vehicles": [{ "plate": "ABC1234", "fuel": 80 }] } }
   ```
5. `## 🧩 Screens` — por tela: como abre, fluxo, cuidado de ordem ou pré-carregamento.
6. `## 🎨 Design Tokens` — valores exatos e para que servem.
7. `## 🛠️ How to Run`.
8. Rodapé com autor.

## Estilo
- Inglês por padrão; outro idioma se o projeto ou o usuário pedir.
- Frase concreta: "Garagem com filtro por categoria e busca por placa", não "design moderno e responsivo".
- Ao atualizar um README existente, preserve o que o usuário escreveu e mude só o que o código contradiz ou acrescenta.

Antes de entregar, confira cada comando, evento e valor contra o arquivo de origem e diga o que não deu para confirmar.

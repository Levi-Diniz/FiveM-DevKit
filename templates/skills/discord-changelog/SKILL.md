---
name: discord-changelog
description: Generate a short pt-BR changelog of finished work, formatted for Discord, ready to copy and paste. One line per change with a type tag (NOVO, ADIÇÃO, AJUSTE, OTIMIZAÇÃO, CORREÇÃO, REMOVIDO) mapped from Conventional Commits, no descriptions. Use when the user asks to "gerar o changelog", "changelog pro Discord", "o que eu mando no Discord", or to summarize updates for the team/server.
---

# Changelog para o Discord

Gera a lista de atualizações que o usuário cola no Discord. Formato curto: **uma linha por mudança, sem descrição**. É um aviso interno, então não explique o que é o script nem por que a mudança foi feita.

## Formato (seguir exatamente)

```
- `NOVO` **Desafio:** adicionado o resource `desafio`.
- `ADIÇÃO` **Futebol:** adicionado botão de intervalo.
- `AJUSTE` **Liberado:** ajustada a janela que abre ao clicar em "liberado".
- `OTIMIZAÇÃO` **Garagem:** reduzido o uso de CPU ao abrir a lista de veículos.
- `CORREÇÃO` **Arena:** corrigido o carregamento da imagem do local da arena.
- `REMOVIDO` **Loja:** removido o limite de compras diárias.
```

Linha = `` - `ETIQUETA` **Script:** <verbo no particípio> <o quê>. ``

- **Script** = nome amigável do resource/sistema (Futebol, Arena, Garagem), com a primeira letra maiúscula.
- Verbo no particípio, concordando com o substantivo: adicionado/adicionada, corrigido, ajustada, removido, otimizado.
- Uma frase curta, terminando com ponto. Se precisar de "e" para juntar duas coisas, provavelmente são duas linhas.
- Sem cabeçalho, data ou assinatura: o Discord já mostra autor e data. Só inclua um título se o usuário pedir.

## Etiquetas (vêm dos Conventional Commits)

| Commit | Etiqueta | Quando |
|---|---|---|
| `feat` (resource inteiro novo) | `NOVO` | Script novo. Só o nome do resource entre crases, **sem descrever o que ele faz**: `adicionado o resource \`desafio\`.` |
| `feat` (em resource existente) | `ADIÇÃO` | Recurso novo dentro de algo que já existe |
| `refactor`, `style`, mudança de comportamento | `AJUSTE` | Muda algo que funcionava, sem ser bug |
| `perf` | `OTIMIZAÇÃO` | Desempenho |
| `fix` | `CORREÇÃO` | Bug corrigido |
| remoção de funcionalidade | `REMOVIDO` | Algo retirado |

**Ordem das linhas:** NOVO → ADIÇÃO → AJUSTE → OTIMIZAÇÃO → CORREÇÃO → REMOVIDO. Dentro do mesmo tipo, agrupe por script.

**Não entram:** `docs`, `test`, `chore`, `ci`, mudanças de build/dependência, renomes internos, código formatado. Só o que um jogador, staff ou dono do servidor percebe.

## De onde tirar as mudanças

1. **Contexto da conversa:** se o trabalho foi feito nesta sessão, use o que foi entregue.
2. **Git:** se o usuário der um período ou referência ("desde ontem", "desde a tag v1.2", "dos últimos commits"), leia `git log --oneline <intervalo>` e, quando a mensagem do commit não bastar, o diff (`git show --stat <hash>`). Sem período informado, pergunte desde quando, ou use os commits ainda não enviados (`git log @{u}..`) se houver upstream.
3. **Servidor com vários resources:** o nome do script sai da pasta que contém o `fxmanifest.lua` do arquivo alterado (ex.: `resources/[jogos]/futebol/...` → **Futebol**).

Vários commits sobre a mesma mudança viram **uma linha só**. Um `fix` de algo que foi criado no mesmo período não entra: conta só o `NOVO`/`ADIÇÃO`.

Na dúvida sobre o que uma mudança faz para quem usa, pergunte. Não invente.

## Entrega

1. Mostre o changelog dentro de um bloco de código (` ``` `) para o usuário copiar sem perder a formatação do Discord.
2. Copie também para a área de transferência, se o ambiente permitir:
   - Windows (PowerShell): `Set-Clipboard -Value $texto`
   - macOS: `pbcopy` · Linux: `xclip -selection clipboard` ou `wl-copy`
   Diga em uma linha que já está copiado.
3. O Discord aceita até 2000 caracteres por mensagem. Se passar disso, divida em blocos separados, sem quebrar uma linha no meio.

## Postar no Discord

- **Nunca poste usando a conta pessoal do usuário** (token de usuário / self-bot): é proibido pelos termos do Discord e pode banir a conta. Recuse mesmo se for pedido e ofereça o webhook.
- **Webhook** (opcional): só se o usuário fornecer a URL do webhook do canal. Mostre a prévia e **peça confirmação antes de cada envio**. Envie com `content` em JSON (UTF-8) e, se ele quiser, com `username`/`avatar_url`. Nunca salve a URL do webhook em arquivo versionado.

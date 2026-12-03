---
name: nui-qa
description: Verify a FiveM NUI (buttons, callbacks, screens, keys) with a fixed scope and time budget instead of testing everything. Use when the user asks to test, validate, QA or "check that everything works" in a NUI, after building or reverse-engineering one, or before handing off a UI change. Prevents hours-long exhaustive click-through sessions.
---

# QA de NUI com escopo e orçamento

## Princípio

Verificar **o que mudou e o que pode quebrar**, não a UI inteira. Uma sessão de QA que testa cada botão de cada tela leva horas e acha quase nada a mais. Defina o escopo antes, teste por risco, pare no orçamento e reporte o que ficou sem cobertura.

> Complementa a rule `verification.md` (build, typecheck, lint) e a skill `nui-reverse-engineering`. Rode estas primeiro; esta skill cobre só o comportamento.

---

## 1. Defina o escopo e o orçamento (antes de abrir qualquer coisa)

Escreva em 3 linhas:
- **Escopo:** arquivos/telas alterados (`git diff --stat`) e o que depende deles.
- **Orçamento:** padrão de **15 verificações** e **20 minutos**. Só aumente se o usuário pedir.
- **Fora de escopo:** o que não será testado e por quê.

Se o usuário pedir "teste tudo", proponha o orçamento acima e a lista priorizada antes de começar.

## 2. Inventário barato (sem executar nada)

```bash
grep -rn "RegisterNUICallback" client-side/ client/   # NUI → Lua
grep -rn "SendNUIMessage"      client-side/ client/   # Lua → NUI
grep -rn "fetchNui(" src/                              # chamadas do front
```

Monte a tabela de contrato (nome, payload, resposta) e cruze as duas pontas:
- callback chamado no front e **não registrado** no Lua (e o inverso);
- `RegisterNUICallback` sem `cb(...)` em todos os caminhos (a NUI fica pendurada);
- nome com maiúscula/minúscula diferente entre front e Lua.

Isso já encontra a maior parte dos bugs **sem abrir o jogo**.

## 3. Priorização por risco

Teste nesta ordem e **pare quando o orçamento acabar**:

| Prioridade | O que | Exemplo |
|---|---|---|
| P0 | Abrir e fechar (mensagem, Esc, foco/cursor devolvido) | UI não fecha = jogador travado |
| P0 | Callbacks que gravam algo (comprar, salvar, aplicar) | valor errado salvo |
| P1 | Fluxo principal de ponta a ponta, uma vez | abrir → escolher → confirmar → fechar |
| P1 | Estados de erro/vazio (lista vazia, resposta `false`, payload faltando) | tela branca |
| P2 | Bordas (limite min/max, wraparound, double-click) | +/− passando do limite |
| P3 | Visual | só se o escopo for visual |

**Não faça:** clicar todos os itens de uma lista gerada por dados (teste 1 primeiro, 1 último e 1 do meio), repetir o mesmo fluxo em cada aba que usa o mesmo componente, ou testar telas que não estão no diff.

## 4. Ferramentas, da mais barata à mais cara

1. **Estática:** `pnpm build`, typecheck, lint, o inventário do passo 2.
2. **Browser com mock** (`pnpm dev` + `debugData` / `fetchNui` mockado): cobre P1/P2 sem o jogo. Registre no mock o que cada callback devolveria.
3. **In-game:** só para P0 e para o que depende do CEF (foco, cursor, `SetNuiFocus`, teclas, performance). Rode `refresh` + `ensure <resource>`, abra uma vez, siga o roteiro curto.

Se um passo falhar, **corrija ou anote e siga**; não reinicie a sessão inteira de testes.

## 5. Relatório (obrigatório, curto)

```
Escopo: ...            Orçamento: usou X/15 verificações, Y min
OK:        <lista de 1 linha cada>
Falhou:    <o que, onde (arquivo:linha), como reproduzir>
Não testado: <lista e motivo>   ← sempre preencha
```

Nunca escreva "tudo funciona". Escreva o que foi verificado e o que não foi.

## Armadilhas

| Sintoma | Causa provável |
|---|---|
| UI abre mas não responde | `SetNuiFocus` não chamado, ou callback sem `cb` |
| UI não fecha com Esc | tecla tratada só no front, sem callback de close |
| Funciona no browser, falha no jogo | `/alpha` do Tailwind, `color-scheme`, regra de CEF (ver `fivem-nui`) |
| Valor salvo errado | off-by-one Lua (1-based) × JS (0-based) |
| Teste "passou" mas nada mudou | mock devolve sempre sucesso; teste também o caminho de erro |

## Critério de pronto
1. Escopo e orçamento declarados no início.
2. Inventário de contrato cruzado (front × Lua) sem divergência.
3. P0 verificado; P1 verificado uma vez.
4. Relatório com a seção "Não testado" preenchida.

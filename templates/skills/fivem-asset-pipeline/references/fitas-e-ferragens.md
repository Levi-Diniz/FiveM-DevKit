# Fitas, alças e ferragens

Para mochila, colete, cinto, coldre: qualquer peça com fita de nylon passando por fivela, argola ou trava. Método aprovado pelo usuário no modelo de alta da mochila tática (Blender 5.3). A versão de jogo dessas fitas ainda não foi testada em jogo.

- [Regras](#regras) · [Caminho por ferragem](#caminho-por-ferragem) · [Script](#script) · [Conferência](#conferência) · [Erros já cometidos](#erros-já-cometidos) · [Versão de jogo](#versão-de-jogo)

## Regras

1. **Cada fita é uma tira contínua.** Não crie "fita de cima" e "fita de baixo" que se encontram na argola: o usuário rejeitou isso. Se ela dá a volta numa barra, a malha dá a volta na barra.
2. **A ferragem tem vão de verdade.** Fivela é moldura e barras separadas por aberturas, não um bloco com relevo. A fita entra por um lado e sai pelo outro.
3. **Fita e ferragem nascem juntas**, do mesmo trilho. Fivela posicionada depois, por coordenada, fica flutuando ou enterrada.
4. **Antes de modelar, amplie cada ferragem na referência** (`medir_referencia.py`) e anote o que passa por cima e o que passa por baixo. Sombra escura ao lado de uma barra é vão com fita mergulhando.

## Caminho por ferragem

| Ferragem | O que a fita faz | Passo no script |
|---|---|---|
| Argola D | prega costurada: desce, dá a volta na barra reta, sobe por trás e segue por baixo | `argola_d(s)` |
| Trava do peitoral, regulador de plástico | por baixo da moldura, por cima da barra do meio, por baixo da moldura | `triglide(s)` |
| Regulador lateral de metal | igual, com barras finas | `triglide(s, metal=True)` |
| Fivela metálica com lingueta | por baixo da borda, sobe na janela, por baixo da barra central, por cima da última | `slide(s)` |
| Argola retangular | por baixo da primeira barra, por cima da segunda; a fita continua até o ilhós | `argola(s)` |
| Engate rápido, ponta fixa | volta na barra e retorna por cima, costurada | `volta_fim(s)` + `engate(..., "barra", ...)` |
| Engate rápido, ponta regulável | por baixo da moldura, volta na barra, retorna por cima com a ponta solta | `volta_regulavel(s)` + `engate(..., "escada", ...)` |

## Script

`scripts/fitas.py` já resolve malha, curvas, folgas, costuras e conferência. Importe e encadeie os passos na ordem em que a fita passa:

```python
import sys; sys.path.insert(0, r"<skill>/scripts")
import numpy as np, fitas as f

w = f.mm(25)
z = np.linspace(550, 230, 12); x = np.interp(z, [230, 350, 550], [127, 110, 98])   # centro da alça, medido nela
pontos = [(f.mm(a), f.mm(400), f.mm(b)) for a, b in zip(x, z)]                    # fora da peça, atrás das costas
tr = f.trilho_na_superficie(["Alça de ombro E"], pontos, (0, -1, 0), largura=w)   # projeta, apoia as bordas e tensiona
alca = f.Fita("Fita da alça E", tr, w).ir(0).argola_d(60).triglide(120).ir(tr.L).tecer()
print(f.conferir(alca), f.penetracao(alca.obj, "Alça de ombro E"))   # [] = nada se atravessa; menos de 0,5 mm na alça
```

- `s` é a distância ao longo do trilho, em `u` (1 u = 1,67 mm; `mm()` converte). `tr.L` é o comprimento e `tr.perto(ponto)` acha o `s` de um ponto.
- Deixe pelo menos 35 u entre duas ferragens: cada uma aplaina cerca de 12 a 20 u do trilho para cada lado.
- Larguras comuns: 25 mm (alça, compressão), 38 mm (barrigueira), 50 mm (cinto).
- O engate precisa de duas fitas, uma de cada lado, com as barras em `±(corpo + 5)`. O exemplo está em `biblioteca()`, no fim do script.
- Fita larga em superfície muito curva (painel MOLLE): projete uma grade inteira na largura, não só a linha do centro.

Biblioteca com as 7 ferragens montadas, marcadas como asset para arrastar no Asset Browser:

```bash
"$B" -b --python $S/fitas.py -- --biblioteca "Biblioteca de ferragens.blend" --render .
```

## Conferência

`conferir()` mede a penetração em mm entre a fita e cada ferragem. Passe os engates em `extras`. Use `penetracao(fita, "Corpo")` contra o corpo e o acolchoado. Só depois renderize de perto, de frente **e de lado**: a vista de lado mostra se a fita dá a volta mesmo.

## Erros já cometidos

| Sintoma | Causa | Correção |
|---|---|---|
| Fivela atravessa a fita nas pontas | peça rígida sobre trilho curvo | `Trilho.reto()` no trecho (os passos já chamam) |
| Fivela deslocada para um lado | centro tirado de uma coluna da malha, não da média das bordas | usar `tr.quadro(s)` |
| Argola girada em relação à fita | largura da fita não perpendicular ao caminho | `W = T × N`, nunca um eixo fixo |
| Fita encolhe e morde a barra | a suavização reduz o raio da volta | folga de .45 u; não diminua |
| Fita amassada em canto côncavo | fita seguindo o fundo do vale | aumentar `tensao`: fita esticada faz ponte |
| Fita comprida com emenda visível na trama | UV recomeçando | uma fita, uma UV contínua no comprimento |

## Versão de jogo

O modelo de alta passa de 100 mil tris só em fitas e costuras: ele serve para o bake. Na malha de jogo:
- costura, nervura e espessura da fita vão para o normal map: tire a costura com `--skip Costura` no `lowpoly.py`;
- fita vira tira fina e ferragem vira silhueta simples, refeitas à mão, porque o decimate rasga peça fina;
- mantenha em geometria o que aparece no contorno: argola D, fivela de engate e pontas soltas;
- orçamento e LODs: [optimization.md](optimization.md).

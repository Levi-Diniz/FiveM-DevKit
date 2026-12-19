# Uso no Lua

- Flags do `TaskPlayAnim`: `1` loop, `2` para no último frame, `49` parte de cima em loop com controle do jogador.
- `.ycd` em `stream/` é carregado pelo resource sem entrada no `fxmanifest.lua`. Reinicie o resource e reconecte o cliente.
- A animação não tem deslocamento próprio (root motion): mova por script, mantendo a velocidade vertical.

```lua
local function LoadAnim(Dict)
	RequestAnimDict(Dict)

	local Timeout = GetGameTimer() + 5000
	while not HasAnimDictLoaded(Dict) and GetGameTimer() < Timeout do
		Wait(0)
	end

	return HasAnimDictLoaded(Dict)
end

-- a cada frame, depois de LoadAnim(Dict)
if not IsEntityPlayingAnim(Ped,Dict,"fwd",3) then
	TaskPlayAnim(Ped,Dict,"fwd",6.0,-6.0,-1,1,0.0,false,false,false)
end

local Forward = GetEntityForwardVector(Ped)
local Velocity = GetEntityVelocity(Ped)
SetEntityVelocity(Ped,Forward.x * Speed,Forward.y * Speed,Velocity.z)
```

- `LoadAnim` devolve `false` quando o nome do dicionário está errado ou o arquivo não chegou ao cliente; sem o limite de tempo, o laço nunca terminaria.
- `Speed` é a velocidade da passada (`speed()` em `crawl_ref2.py`); outro valor faz a mão escorregar.
- Confira em runtime se a cabeça aponta para a frente da entidade, comparando os ossos `31086` (cabeça) e `11816` (pelve). Se o produto escalar com `GetEntityForwardVector` for negativo, inverta `Speed`.
- Ajuste o ritmo no próprio clip. Não conte com `SetEntityAnimSpeed`: no projeto de origem foi tratado como efeito só local.

## Queda com ragdoll
Sem confirmação específica em jogo; os limites são estimativas.

1. **Entrar:** `vz < -3.5`, ou `IsPedFalling` com `GetEntityHeightAboveGround(Ped) > 2.0` (para degrau e meio-fio não dispararem).
2. **No ar:** `SetPedToRagdoll` a cada frame e `SetEntityProofs` só de colisão, para ignorar o dano de queda.
3. **Pousar:** quando a velocidade vertical fica estável por 400 ms, `ClearPedTasksImmediately`, ajuste o heading pela linha pelve → cabeça e toque o clip de se levantar com flag `2`.
4. **Sair:** espere `GetAnimDuration` e volte ao controle normal.

Todo caminho de saída (revive, morte, cancelamento) precisa desligar o `SetEntityProofs`.

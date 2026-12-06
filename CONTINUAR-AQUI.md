# Continuar daqui — trocar o visual do jogo pelos desenhos do usuário (etapa 9)

Nota de passagem escrita em 04/12/2026, no outro PC, pelo Claude Code. O usuário trocou de
máquina e quer continuar deste ponto. **Claude: leia este arquivo inteiro e siga.**

## O pedido do usuário

"Quero trocar tudo do design: mudar os personagens e o cenário, com meus desenhos, usando o Blender."

Combinamos:
- O usuário desenha e modela no Blender; o Claude encaixa os modelos no jogo.
- **Trocar uma peça de cada vez**: se `art/modelos/<grupo>/<nome>.glb` existe, o jogo usa o modelo;
  se não existe, usa a peça feita por código. O jogo nunca quebra no meio.
- Começar por uma **peça parada e simples** (sugestão: `placa_trilha` ou `rancho_casa`) para
  aprender o caminho Blender → jogo. Depois vegetação e, por último, personagens e bichos
  (que precisam de esqueleto e animações).

## O que já está pronto

- Backup: `..\backups\etapa9-antes-dos-modelos`.
- `scripts/modelos.gd` (classe `Modelos`): `Modelos.criar("grupo/nome", colisao)` devolve o modelo ou
  null. Gira meia volta para a frente da vista Frontal do Blender virar o −Z do jogo; com `colisao`,
  cria colisão trimesh se o modelo não trouxer objetos `-col`. Usa `ResourceLoader.exists`
  (funciona no APK).
- Encaixes ligados (✅ na lista): `rancho_casa`, `rancho_galpao`, `rancho_palanque`, `placa_rancho`
  (`rancho.gd`), `placa_trilha` (`main.gd _trail_sign`) e todos os objetos dos desafios via
  `Props.make` (menos `peixe` e `vaga_lume`, cuja animação em `challenge.gd` depende das peças internas).
- Testado: uma casa feita no Blender carregou, ganhou colisão, a porta ficou de frente para o terreiro,
  e a captura `--rancho=0` mostrou a casa no lugar. Autoteste TUDO OK. O modelo de teste foi apagado.
- Pastas:
  - `art/desenhos/<grupo>/`: desenhos do usuário (tem `.gdignore`, não entra no jogo).
  - `art/blender/`: `MODELO-BASE.blend` (escala com pessoa de 1,75 m, seta da frente e o exportador
    embutido) e `exportar_para_o_jogo.py`. Tem `.gdignore`.
  - `art/modelos/{cenario,objetos,vegetacao,personagens,bichos}/`: os `.glb` que o jogo usa.
  - `art/texturas/`: texturas desenhadas.
- **`art/modelos/LISTA.md`**: todas as peças, nomes de arquivo, tamanhos, estado ✅/🔧 e regras do Blender.
  **Mostre essa lista ao usuário.**
- O exportador: `.blend` salvo em `art/blender/<grupo>/<nome>.blend` → Run Script →
  `art/modelos/<grupo>/<nome>.glb`. Esconde objetos `REF_*` e informa quantos triângulos tem.
  Testado no Blender 5.1. Sem janela (`blender -b`) o aviso final é pulado, porque derruba o Blender.

## Andamento no notebook (04/12/2026)

- Blender 5.3 instalado; exportador testado nele.
- `Jogar.bat` agora importa os modelos novos antes de abrir (`--headless --import`).
- O usuário escolheu começar pela **`placa_trilha`**. Captura para conferir: `--shot=... --placa=1`.

## Próximos passos

1. Ver se o Blender está instalado nesta máquina (`C:\Program Files\Blender Foundation\`); senão,
   `winget install BlenderFoundation.Blender`.
2. Mostrar ao usuário a `LISTA.md` e perguntar por qual peça ele quer começar. Ajudar com o
   primeiro modelo (escala, origem no chão, frente, exportar).
3. Quando chegar um `.glb`: rodar o jogo (`--shot` com `--rancho=0` para ranchos, ver `LEIAME.md`),
   conferir tamanho, frente e colisão, e rodar o autoteste.
4. Para cada peça 🔧 que o usuário modelar: ligar o encaixe no script dela (mesmo padrão:
   `Modelos.criar(...)`, senão o código antigo). Personagens e bichos: trocar a animação por código
   (`npc/rig.gd`, `tropeiro.gd`, `mule.gd`, `fauna.gd`, `perigos.gd`) por `AnimationPlayer` com as
   animações do modelo. Combinar antes com o usuário os nomes das animações.
5. Vegetação: os modelos entram no MultiMesh de `vegetation.gd`/`flora.gd` (versão perto/longe e o
   vento do `tree.gdshader`). Combinar uma malha "perto" e uma "longe", ou gerar a "longe" com Decimate.
6. Atualizar o `CLAUDE.md` (seção Etapa 9) e o `LEIAME.md` a cada passo.

## Outras coisas em aberto

- **Mula do assobio (bug intermitente)**: em `montaria.gd`, estado `"vindo"`, o passo
  `minf(..., d - COME_STOP)` deixa a mula a 2,8000001 m, e `if d <= COME_STOP` nunca fica verdadeiro.
  O autoteste "assobio [R]: a mula vem até o jogador" falha às vezes. Correção sugerida:
  `if d <= COME_STOP + 0.05:`. **Aplicada no notebook em 04/12/2026** (o usuário aprovou); autoteste TUDO OK.
- **Versão Android**: `..\caminho-das-tropas-android` (ver `LEIA-ANDROID.md` lá). É um espelho desta pasta
  mais a camada `mobile/`. Os modelos `.glb` vão juntos na sincronização. Atenção ao peso no celular
  (contar triângulos).
- **Ferramentas do Android só existem no outro PC**: o vigia que regera o APK sozinho só funciona lá,
  com uma sessão do Claude Code aberta. Neste PC, `GerarAPK.bat` precisaria de JDK 17 + Android SDK.

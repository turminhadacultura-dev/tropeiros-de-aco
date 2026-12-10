# Os efeitos sonoros

Os efeitos são os **sons pontuais** do jogo: os passos, o sino, o tiro, o esturro da onça.
Hoje quase todos são **sintetizados em tempo real** por `scripts/audio.gd` (a classe
`Ambience`) — o código gera as ondas, e por isso soa "de videogame". Vários sons das fases
novas (a correnteza do Iapó, os tiros dos Irmãos Gatilho, a cascata da Fase 4) **não existem
de todo**: essas partes do jogo estão mudas.

**A lista completa do que baixar está em
`..\..\..\Conteúdo\EFEITOS-SONOROS-TROPEIROS-DE-ACO.md`** — com o nome exato do arquivo, o
que é o som, onde ele entra no jogo e a duração.

## Como colocar um efeito aqui

1. Baixe o som (a lista diz onde procurar). Prefira licença **CC0** ou **CC-BY**.
2. Coloque o arquivo baixado em `..\..\..\Conteúdo\_tools\audio\baixados\`, com o
   **nome exato** da lista (`passos_grama.wav`, `correnteza.mp3`...). O nome do arquivo
   é o que o script reconhece.
3. Rode o conversor, da pasta `..\..\..\Conteúdo\_tools\audio\`:
   ```
   python efeito_para_ogg.py
   ```
   Ele corta o efeito no comprimento da lista, passa para mono 22050 Hz e grava o
   `.ogg` **aqui nesta pasta**. Ele também diz **quais dos 64 ainda faltam**.
4. O Godot importa sozinho na próxima vez que rodar (`--import`, ou o `Jogar.bat`).
5. **Anote a fonte e o autor** — acrescente uma linha na tabela de crédito abaixo.

## Formato

**OGG Vorbis, mono, 22050 Hz.** O mono porque o som é posicional (`AudioStreamPlayer3D`) e
estéreo dobra o tamanho do APK sem mudar nada; os 22050 Hz porque é a taxa que o
`Ambience.RATE` já usa.

O conversor é `..\..\..\Conteúdo\_tools\audio\efeito_para_ogg.py` (Python: `soundfile`
decodifica, `libsndfile` grava o OGG — **escrevendo em pedaços**: gravar o arquivo de uma
vez derruba o libsndfile). Ele recusa um arquivo cujo nome não está na lista, para não
entrar um efeito errado por acidente.

## O que já está aqui (e o que ainda não está ligado)

Já convertidos, do acervo do projeto (sons do **PacDV**, que pedem crédito):

| Arquivo | Veio de | Onde entra |
|---|---|---|
| `correnteza.ogg` | `musicas/river-1.mp3` | a Fase 5 (a corredeira que se atravessa nadando) |
| `cascata.ogg` | `musicas/cachoeira-1.mp3` | a Fase 4 (a cascata que sobe) |
| `chuva.ogg` | `musicas/rain-6.mp3` | `chuva.gd` — as fases 2, 5 e 8 |
| `moncao.ogg` | `musicas/rain_3.wav` | a Fase 5 (a chuva da monção) |

**Nenhum deles está ligado ainda.** Os arquivos aqui ainda não são usados pelo jogo: falta
ligar cada efeito no lugar do sintetizado (em `scripts/audio.gd`, `scripts/player.gd`,
`scripts/perigos.gd`, `scripts/fauna.gd`, `scripts/combate.gd` e nos `scripts/chefe_*.gd`).
Isso é uma etapa à parte, depois que os arquivos estiverem baixados.

## Crédito

| Arquivo | Fonte | Licença |
|---|---|---|
| `correnteza.ogg`, `cascata.ogg`, `chuva.ogg`, `moncao.ogg` | PacDV Sound Effects | pede crédito |

_(preencher quando baixar os da web)_

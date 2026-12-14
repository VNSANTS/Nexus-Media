# NEXUS MEDIA • O Sinal

O EP02 acompanha Lia no cais de uma vila submersa. Um sino toca e o farol responde com o sinal que só o pai dela conhecia.

## Produzir no Windows

Abra o PowerShell dentro de voxel_cpu. Requer Python 3.12 x64 e a fonte Arial Bold do Windows. O primeiro uso requer internet para o PyPI e a voz Faber. Os arquivos seguintes saem localmente, sem Minecraft, credenciais ou publicação.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install --only-binary=:all: -r requirements.txt
.venv/Scripts/python check.py
.venv/Scripts/python studio.py
.venv/Scripts/python audit.py out/0/draft
.venv/Scripts/python studio.py --profile master
.venv/Scripts/python audit.py
```

| Perfil | Resolução | FPS | Uso |
|---|---|---:|---|
| draft | 270 × 480 | 12 | montagem |
| preview | 540 × 960 | 24 | movimento |
| master | 1080 × 1920 | 30 | entrega |

Cada execução escreve em `out/<semente>/<perfil>`. Abra O-Sinal.mp4. A pasta também contém story.json, storyboard.png, mix.wav, voice.json, pt-BR.srt e validation.txt. O vídeo já inclui legendas visíveis. O SRT serve para edição. A auditoria cria frames.png com imagens efetivamente decodificadas e audit.json com o hash da versão local.

## Variar o episódio

```powershell
.venv/Scripts/python studio.py --seed 1
.venv/Scripts/python studio.py --script falas.json
```

O primeiro comando gera a história do desaparecimento. A semente escolhe entre dois enredos e combina variações de parentesco, tempo e desfecho. O segundo aceita um arquivo UTF-8 com uma lista JSON de oito strings de 2 ou mais palavras e até 48 caracteres. Use frases curtas. A pasta usa um identificador derivado do arquivo. O áudio recusa falas que não cabem após ajuste de velocidade.

O roteiro segue oito planos de quatro segundos. Mantenha a sequência lago, vila, corrida, farol, lembrança, resposta, margem e revelação. Para criar outra encenação, edite landscape e frame em studio.py, o corpo em lia.py e as deixas em audio.py. A geração é combinatória e a animação é coreografada. Não há interpretação visual livre de um texto arbitrário. As faces são ordenadas por profundidade aproximada. Interseções em poses novas exigem revisão. A água usa faixas animadas e reflexos estilizados. A luz combina sombreamento direcional, névoa, halos e projeção de sombra no piso.

## Operação

Os quadros RGB seguem pela entrada padrão do FFmpeg incluído no imageio-ffmpeg. A saída temporária só substitui o MP4 depois da decodificação. Se houver interrupção, repita o comando para regenerar o perfil desde o início. Os arquivos auxiliares são reescritos antes da validação. Evite duas execuções no mesmo destino. Guarde o WAV para repetir a locução exata.

Veja [áudio e licenças](AUDIO.md), [avaliação das sete integrações](VIABILIDADE.md) e [critérios](SPEC.md). README.md e render.py pertencem ao EP01 e permanecem intactos. Para reverter a integração basta voltar à branch anterior. Os ambientes, pesos e vídeos ficam fora do Git.

# Conferência de 14/12/2026

Consulte [STUDIO.md](STUDIO.md) para reproduzir. O Windows informou Intel Core i5 660 a 3,33 GHz e 8.379.285.504 bytes de RAM instalada visível ao sistema. Python 3.12.10, FFmpeg 7.1 via imageio-ffmpeg. Nenhuma GPU dedicada usada. A execução master incluiu síntese, montagem, codificação e primeira verificação. Houve outro teste concorrente em parte do intervalo. Os tempos são observações locais.

| Verificação | Evidência |
|---|---|
| EP01 | git diff main -- README.md render.py vazio no projeto local. O comparativo local usou cópia temporária com Arial em vez de DejaVu. |
| Regressão | check.py passou na repetição das oito imagens, limites dos planos, acentos e rejeição de lista vazia. pip check sem conflitos. |
| Prévia draft | Sementes 0 e 1 aprovadas por audit.py. Cada uma tem 384 quadros em 32 s. Tempo de produção 29,18 s e 30,29 s. Perfil intermediário 540p não medido. |
| Master | 138,05 s. Durante o processamento, picos de conjunto de trabalho observados de 238.149.632 bytes para Python e 265.302.016 para FFmpeg. Não representam consumo total. |
| Revisão independente do arquivo | audit.py decodificou de novo o MP4 fechado com FFmpeg, conferiu H.264, AAC estéreo, legendas, duração das falas, PCM e oito amostras distintas. Ver EP02-audit.json. |
| Estética e som | Inspeção visual de 32 amostras da prévia e 8 do master. Escuta amostral da prévia. A avaliação visual é qualitativa, sem teste de audiência. |

Falhas corrigidas durante o desenvolvimento incluíram ocultação dos olhos, câmera atravessando a personagem, texto com acentos corrompidos e vetor inteiro em uma transição. As integrações opcionais foram avaliadas documentalmente. Não houve publicação de vídeos ou envio de pesos ao GitHub. Método orientado pelas competências do Ai-skills no commit 3c5d170fab8b988023c725b7fd1bc1a9f93e117b.

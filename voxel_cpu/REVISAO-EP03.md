# Revisão do EP03

## Evidências observáveis

- O episódio tem 12 planos orientados por texto e cinco ambientes. O teste sem colchetes usa prosa.txt e exercita os outros três. O arquivo planos.json da prévia bateu byte por byte com o do modo de planejamento e do master.
- A prévia do episódio tem 576 quadros e 48 s. A segunda contagem por framecrc verificou a sequência de apresentação. A prévia independente de prosa gerou 144 quadros em 12 s e foi verificada pelo mesmo método.
- check.py e test_livre.py passaram. A suíte cobre a repetibilidade do EP02, as duas íris na gruta, 36 poses com entrada de voz, ator, negação, mudança de lugar, texto sem suporte e entradas inválidas.
- A revisão das pranchas revelou luzes à frente dos rostos, a abertura da porta estourada e uma lanterna que aparecia entre cortes. O motor passou a compor a luz do fundo antes dos atores, reduziu a luz da porta e manteve a décima segunda lanterna apagada em cena até a revelação.
- O primeiro render com movimento da boca falhou no segundo plano. O teste de comprimento do vetor de volume corrigiu o erro. A escuta da primeira mixagem levou à redução dos passos e do tique-taque.
- No master, o Windows reportou picos observados de aproximadamente 255 MiB para Python e 257 MiB para FFmpeg durante a codificação. Os números são leituras dos processos e não representam consumo total. A prévia rodou em paralelo durante parte do teste. O equipamento reportou Core i5 660 no EP02.
- A evolução visual foi avaliada por inspeção de quadros. O motor reaproveita o desenho da Lia, acrescenta luz local, sombras, brilho difuso e suavização por superamostragem. O movimento é coreografado e a ordenação das faces continua aproximada. Não há pesquisa de audiência ou garantia de superioridade estética.
- Os vídeos permanecem locais. A branch contém código e evidências textuais. O Piper pode variar a interpretação de uma execução para outra. O hash identifica a cópia produzida, sem garantia de reproduzir os mesmos bytes em nova síntese.

## Arquivo final verificado

O master tem 48 s, 1080 × 1920, H.264 com AAC estéreo e 1.440 quadros a 30 FPS. A produção até a primeira verificação levou 498,43 s. A etapa posterior ajustou o áudio em −2,4 dB sem recodificar a imagem e mediu −14,1 LUFS e pico real de −3,0 dBTP. O FFmpeg não sinalizou trecho preto nem congelamento nos limiares documentados. A conferência independente confirmou todos os timestamps e as 12 legendas. O PCM decodificado tem 18,87 ms adicionais, dentro de um pacote AAC e abaixo da duração de um quadro.

Foram examinadas 48 imagens do master, a comparação com o EP02 e a fala final do pai no MP4. As amostras mostram a ponte surgindo, a luz antes da abertura e a mudança de estado da última lanterna. Isso não constitui inspeção humana de cada quadro. O perfil preview intermediário não foi renderizado.

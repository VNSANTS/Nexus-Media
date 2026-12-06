# Progresso da Operação 001

## 2026-12-06

- Auditado Purffle Shorts 3.1.0 no commit `ebb616f`. Inventário, cobertura e limites constam na [auditoria](nexus-auditoria.md).
- Implementados briefing verificável, fila SQLite, liberação com horário e fuso, deduplicação, três tentativas automáticas, reserva com expiração, reprocessamento e eventos persistentes. Adicionados comandos de pesquisa por RSS e rascunho opcional com Ollama local.
- A voz local falhou na primeira tentativa do ensaio por falta de uma biblioteca compartilhada. O erro foi registrado. A instalação local da biblioteca permitiu executar a tentativa seguinte. Essa execução revelou a busca upstream de fontes pela rede. O perfil Nexus passou a usar fontes locais e o vídeo abaixo foi renderizado novamente.
- A URL inicial de ciência da NASA não retornou RSS XML válido. O coletor foi movido para o RSS científico do JPL/NASA e retornou uma pauta verificável sobre ondas de Kelvin observadas pelo satélite SWOT.
- A simulação usa corpo de requisição privado e transporte desativado. Nenhum vídeo foi enviado ao YouTube.

## Evidência do primeiro vídeo

**Em Vênus, um dia pode durar mais que um ano** foi renderizado com eSpeak NG em pt-BR, quatro ilustrações locais e legendas presentes no vídeo e em SRT. O tempo das palavras foi estimado a partir de pausas e duração da fala. A NASA informa 2.802 horas ou 116,75 dias terrestres para o dia solar na ficha planetária. [Ficha planetária](https://nssdc.gsfc.nasa.gov/planetary/factsheet/venusfact.html)

| Verificação | Resultado local |
| --- | --- |
| FFprobe | H.264, AAC, 540 × 960, 24 fps, 36,470 s |
| Loudness integrado | −14,06 LUFS |
| Renderização | 13,25 s no ambiente Linux da tarefa |
| Tamanho | 7.084.397 bytes |
| Decodificação completa | `ffmpeg -v error -xerror -i short.mp4 -f null -` concluído com código 0 |
| SHA-256 do arquivo local | `ba6edbd0d3655cc30bdf17bea2b2024361683fbf468034866bcaaae073078774` |

`ruff check .`, `node --check purffle_shorts/web/app.js`, `pip check`, `git diff --check` e os dois testes direcionados do Nexus passaram localmente. Os testes direcionados cobrem agendamento, concorrência, expiração, proteção contra confirmação de tentativa antiga e bloqueio de chamadas de plataforma. A suíte base em sandbox teve 240 testes aprovados, 1 ignorado, 3 falhas e 21 erros por restrição a sockets. Com sockets locais habilitados, a suíte ampliada teve 265 aprovados, 1 ignorado e 1 falha. O teste que falhou revelou que o seletor de fundos do Studio varria o diretório de trabalho quando nenhum fundo estava configurado, incluindo o próprio vídeo Nexus. A busca passou a usar apenas os diretórios configurados, e a suíte passou com os MP4 ainda presentes: 266 aprovados, 1 teste opcional pulado por falta de NumPy. Com NumPy instalado somente no ambiente de teste, os 17 testes de `tests/test_seo_reach.py` passaram, incluindo o caso opcional.

## Validação em CI

A primeira imagem hospedada retornou erro do eSpeak. No Ubuntu 24.04, a listagem confirmou a voz brasileira e o erro detalhado identificou que o eSpeak truncava caminhos absolutos compridos. O sintetizador passou a receber os nomes curtos dos arquivos no diretório de trabalho da tentativa. O teste local com caminho longo e a geração com decodificação no GitHub Actions passaram após a correção em `7ead1fb`. O arquivo de CI tem MP4, SRT, capa e manifesto, com retenção de sete dias. [Execução do CI](https://github.com/VNSANTS/Nexus-Media/actions/runs/47707928855) · [Artefato](https://github.com/VNSANTS/Nexus-Media/actions/runs/47707928855/artifacts/16011708122)

## Pendente de validação

- Windows nativo e Galaxy J6+ indisponíveis no ambiente de desenvolvimento. A divisão entre equipamentos e a configuração WSL2/SAPI foram documentadas.
- A rota de rascunho requer Ollama e um modelo local compatível com a RAM do Windows. O vídeo de referência usa roteiro revisado em JSON.
- A operação real do canal requer autorização explícita, OAuth, vínculo ao ID do canal e acesso às APIs do Google. Quotas, horários de publicação, divulgação sintética, métricas e comportamento em reenvio real ficam pendentes. Supabase e Cloudflare dispensados neste desenho.

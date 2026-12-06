# Operação 001 em simulação

## Instalação

Em Linux (incluindo WSL2, quando disponível), instale Python 3.10+, FFmpeg/FFprobe, eSpeak NG e uma fonte de sistema com acentos. Em Debian/Ubuntu use:

```sh
sudo apt-get install python3-venv ffmpeg espeak-ng fonts-dejavu-core
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
espeak-ng --voices=pt
```

Em Windows nativo, instale Python e FFmpeg/FFprobe disponíveis no PATH e uma voz brasileira detectável pelo Windows PowerShell com System.Speech. Uma voz disponível apenas na interface do Windows pode não aparecer no SAPI. Confira usando PowerShell:

```powershell
Add-Type -AssemblyName System.Speech
(New-Object System.Speech.Synthesis.SpeechSynthesizer).GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Culture.Name }
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
```

Use o Python do ambiente virtual nos comandos seguintes. A rota Windows nativa depende de teste no equipamento. WSL2 usa a mesma voz e instruções Linux.

## Pesquisa e execução

1. Para descobrir uma pauta, execute `python -m purffle_shorts.nexus research notas.md`. O coletor lê o RSS científico do JPL/NASA. Em seguida, anote o que cada fonte sustenta em `sources` e guarde a URL HTTPS canônica. Redija um roteiro original em português brasileiro, com uma quebra por cena. [Briefing de Vênus](../examples/nexus/venus.json)
2. Com Ollama local e um modelo já disponível, é possível iniciar com `python -m purffle_shorts.nexus draft notas.md briefing.json --model MODELO`. Revise o texto, preencha `sources` e confirme que o roteiro está em pt-BR. O rascunho é opcional.
3. Para suas ilustrações JPEG/PNG, preencha `visual_rights` e passe `--media`. Nomeie as imagens com termos presentes em `search_query`. Sem imagens o Purffle desenha fundos procedurais.

```sh
python -m purffle_shorts.nexus enqueue examples/nexus/venus.json --media examples/nexus/illustrations
python -m purffle_shorts.nexus work
python -m purffle_shorts.nexus status
```

Para liberar a geração em horário específico, inclua `--at 2027-01-10T19:00:00-03:00` em `enqueue`. O horário é da fila de render, em segundos UTC internamente. `--root` deve vir antes do subcomando. Reserve um diretório persistente em disco local para a fila. A mesma combinação de roteiro normalizado, fontes e imagens devolve o mesmo ID, inclusive se for enviada de novo com outro horário. Use um agendador do sistema para iniciar `work` a cada minuto, com o diretório de trabalho apontando para a cópia do código e sempre o mesmo `--root`. No Windows, use o Agendador de Tarefas e desative sobreposição de instâncias. Em Linux, use cron ou systemd timer com o caminho absoluto do Python do ambiente virtual.

O estado padrão fica em `data/nexus/queue.sqlite3`. Cada chamada a `work` reivindica um trabalho apto numa transação SQLite. Trabalhos interrompidos são recuperados após uma hora, na próxima chamada ao worker. Erros retornam à fila em 60 e 120 segundos. Após a terceira falha, o trabalho fica em `failed`; corrija a causa e use `python -m purffle_shorts.nexus retry ID`. Os eventos das tentativas anteriores são preservados. Cada tentativa grava em um diretório separado. Só uma reserva ainda válida pode registrar sucesso. Logs do processo saem pelo stderr, e `status` mostra eventos persistentes em JSON. Use backup SQLite com o recurso `.backup` ou faça a cópia com o worker parado.

O worker devolve o diretório com `short.mp4`, `captions.srt`, `cover.jpg`, `script.json`, `metadata.json` e `nexus.json`. O manifesto contém o corpo YouTube marcado como privado, fontes e análise técnica medida. `video_id` e métricas de canal ficam nulos. O worker não carrega `.env` e não expõe comando de upload.

## Divisão entre equipamentos

| Ambiente | Papel inicial |
| --- | --- |
| Galaxy J6+ / Android 10 | Editar notas e briefing, transferir o JSON e imagens ao Windows por cabo, compartilhamento local ou SSH autorizado. O celular fica fora do caminho de renderização. Nenhum uso de root é necessário. |
| Windows sem GPU | Hospedar fila e arquivos, executar produção com libx264 em CPU, preferencialmente no WSL2 com eSpeak NG. A máquina precisa estar acordada no horário de trabalho. |
| GitHub Actions | Rodar teste independente em Linux em cada PR e gerar um artefato comparável. O runner efêmero usa a amostra versionada. Envie apenas arquivos liberados para o repositório, que é público. |

Transfira briefings e ilustrações entre máquinas. O SQLite fica no host do worker, em seu disco local. GitHub Actions valida a mídia com uma fila descartável. Sincronização contínua entre hosts e publicação real exigem outra etapa. Nenhum serviço Supabase ou Cloudflare é necessário para executar esta versão.

# Áudio de O sino

Use Python 3.12 de 64 bits no ambiente virtual do projeto e instale as dependências de áudio junto com as do renderizador. Para testar apenas o áudio no PowerShell, execute

```powershell
.venv/Scripts/python.exe -m pip install numpy==2.2.6 -r audio-requirements.txt
.venv/Scripts/python.exe -c "import audio; audio.make(['O sino tocou no fundo do lago.']*8, '.venv')"
```

Na primeira execução, o módulo baixa os pesos da voz e o JSON de configuração diretamente do Hugging Face, confere os dois SHA-256 e guarda os arquivos na raiz do ambiente virtual. São cerca de 63 MB. Para desativar essa dependência, descarte o ambiente virtual. Sem ambiente virtual o cache fica em ~/.cache/nexus. Se houver falha de hash, confira a origem antes de substituir o arquivo indicado. O roteiro fica no computador. Depois do download, a síntese roda em CPU sem serviço, assinatura ou chave.

A função audio.make recebe oito falas e uma pasta existente. Em cada intervalo de quatro segundos a fala começa em 0,25 s. O sintetizador tenta acomodar falas longas em 3,55 s, sem cortar palavras. Uma exceção pede um texto mais curto se necessário. O resultado contém mix.wav estéreo de 32 s em PCM de 16 bits a 22.050 Hz e voice.json com inícios e durações em segundos. O Piper pode produzir pequenas diferenças entre execuções. Guarde o WAV para preservar uma interpretação específica.

A trilha em ré menor, o sino com parciais inarmônicos, o ruído de água, os passos, os sinais e a transição foram compostos e sintetizados em NumPy para este episódio. Ao alterar o enredo, ajuste os tempos e motivos em audio.py.

## Procedência

- [Piper 1.9.1](https://pypi.org/project/piper-tts/1.9.1/) usa GPL-3.0 ou posterior. O projeto referencia o pacote sem redistribuir binários.
- [Faber, pt_BR, medium](https://huggingface.co/rhasspy/piper-voices/tree/58a8b9408e89ae616f72cdef2df05ebce43aa58d/pt/pt_BR/faber/medium) no repositório rhasspy/piper-voices. O [cartão da voz](https://huggingface.co/rhasspy/piper-voices/blob/58a8b9408e89ae616f72cdef2df05ebce43aa58d/pt/pt_BR/faber/medium/MODEL_CARD) atribui CC0 ao conjunto de dados e informa ajuste a partir do modelo hifi_tts_92. O repositório indica MIT. O cartão não dá uma licença separada aos pesos. O Git do estúdio não inclui o modelo. Não foi treinada ou clonada uma voz neste projeto.

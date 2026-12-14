# Integrações para o estúdio voxel

Revisão documental de 14/12/2026 para Windows, i5 de quarta geração, vídeo integrado e 8 GB compartilhados. Nenhuma das sete opções foi instalada ou medida nesta avaliação. A meta de R$ 0 adicional pressupõe máquina e energia já disponíveis. Acesso ao código não cobre eventuais serviços de IA nem todos os ativos.

| Projeto e fonte | Integração possível | Decisão para o piloto |
| --- | --- | --- |
| [Earshot](https://github.com/Leonxlnx/earshot) · MIT | Renderizar efeitos WAV em CPU com Python 3.10+ e misturar por cena. | Melhor candidato futuro. Testar um som contra a síntese própria antes de ampliar dependências. Evitar extras de aprendizado de máquina. |
| [Blender Skills](https://github.com/arjun988/blender-skills) · MIT | Preparar poses e cenários. O fluxo interativo documentado usa Blender aberto e complemento MCP. | Adiar até testar driver gráfico e memória com uma cena. Para exportação em lote, avaliar primeiro script local sem servidor. |
| [OpenMotion](https://github.com/nexu-io/openmotion) · Apache-2.0 | Compor títulos ou editar após renderizar. A execução a partir do código exige Node, Chromium, FFmpeg e FFprobe. | Evitar outro ambiente de renderização e qualquer dependência de créditos em nuvem. |
| [Lemo Opuscar](https://github.com/lemomo-ai/lemo-opuscar#license) · código MIT | Referência de direção. Guias CC BY-NC 4.0 com permissão adicional para criar filmes comerciais. | Usar direção própria. Não distribuir guias no produto. Demos e material de terceiros têm termos separados. |
| [Jolt Physics](https://github.com/jrouwe/JoltPhysics) · MIT | Pré-calcular transformações de corpos rígidos em C++ e importar por quadro. | Útil em desabamentos. Compilação e ligação com Python desnecessárias para movimentos coreografados. |
| [Effekseer](https://github.com/effekseer/Effekseer) · MIT na raiz | Compor partículas pré-renderizadas com transparência. | Adiar teste de aceleração gráfica. Conferir licenças da ferramenta e do runtime específico antes da distribuição. |
| [VoiceStudio](https://github.com/debpalash/VoiceStudio#license--responsible-use) · AGPL-3.0 | Gerar locuções offline em CPU no Windows. | Memória e latência dependem do modelo. Pesos padrão OmniVoice têm restrição não comercial. Exigir licença compatível para voz e pesos, além de consentimento para clonagem. |

Foram consultados [Skills](https://skills.sh/), [Awesome](https://github.com/sindresorhus/awesome), [Public APIs](https://github.com/public-apis/public-apis), [Free for Dev](https://free-for.dev/), [Awesome MCP Servers](https://github.com/punkpeye/awesome-mcp-servers) e [Awesome LLM Apps](https://github.com/Shubhamsaboo/awesome-llm-apps) como índices. Nenhuma oferta externa desses catálogos foi ativada. Para esse fluxo de oito cenas, a composição local evita cotas, cartão, renovação e envio de roteiros a serviços de terceiros. Um modelo de linguagem residente disputaria memória com o renderizador.

# Nexus Voxel Stories — EP01: O Portal Proibido

Piloto original de 18 s, 720x1280, 24 FPS, H264/AAC. Renderizador de blocos 3D procedural em CPU, sem Minecraft, assets externos ou geradores pagos. Áudio sintetizado; texto na tela, sem narração falada.

## Reprodução
Requer Python 3, numpy, Pillow, FFmpeg com libx264/AAC e fontes DejaVu Sans (ajuste FONT/SMALL para o ambiente local). Execute `python render.py --preview` para amostras e `python render.py` para vídeo completo. Não instala nada automaticamente.

## Próximo trabalho no Codex
Consulte VNSANTS/Ai-skills: find-skills, creative-media-pipeline, nexus-superpowers e deliverable-review. Preserve o piloto, crie um branch separado para mudanças e proponha um pipeline reutilizável de roteiro, cenas, personagens, áudio e exportação. Teste com amostras curtas antes de exportar. Orçamento adicional R$0. Não publique automaticamente.

## Validação
FFprobe: 432 quadros, 24 FPS, 18s, 720x1280, H264/AAC. FFmpeg: decodificação completa sem erros. Primeira tentativa atingiu timeout; projeção vetorizada corrigiu a performance.

# Nexus Voxel Studio — protótipo 0.1

Objetivo: produzir um piloto original de 10 segundos em estilo voxel, sem Minecraft, APIs pagas, modelos generativos de vídeo ou assets externos. Projeto isolado: não altera o PurffleShorts.

## Requisitos
- Godot 4.3 ou superior, edição padrão (não .NET), modo Compatibility/OpenGL.
- FFmpeg para converter AVI em MP4.
- Windows 11, GPU integrada e 8 GB de RAM: configuração-alvo ainda não testada.

## Teste local (PowerShell)
Clone a branch e abra o projeto no Godot. Use o caminho real do executável de console do Godot, descompactado do site oficial https://godotengine.org/download/windows/.

```powershell
git clone -b feat/voxel-studio-mvp https://github.com/VNSANTS/Nexus-Media.git
cd Nexus-Media
$godot = "C:\Godot\Godot_console.exe" # ajuste para o nome real
& $godot --path "$PWD\voxel_studio" --editor
```

Pressione F6/F5 conforme apropriado para pré-visualizar o piloto. Para gravar, feche o editor e execute:

```powershell
& $godot --path "$PWD\voxel_studio" --resolution 540x960 --write-movie "$PWD\pilot.avi" --fixed-fps 30 --quit-after 300
if ($LASTEXITCODE -ne 0) { throw "Falha no Godot" }
ffmpeg -n -i pilot.avi -an -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p pilot.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,duration -of json pilot.mp4
```

Use nomes inéditos para não sobrescrever gravações anteriores. Não use --headless para capturar a imagem.

## Aceite
- MP4 540x960, 30 FPS, aproximadamente 10 segundos, sem quadros pretos ou falhas.
- Personagem caminha, abre porta, câmera revela relíquia luminosa.
- Nenhuma rede ou credencial necessária para renderizar.
- Registrar tempo de renderização, RAM e erros no PC-alvo; não considerar aprovado antes disso.

## Próximos marcos
1. Validar piloto no PC; ajustar resolução/sombras se necessário.
2. Separar catálogo de personagens, cenários, movimentos e câmeras; definir roteiro JSON validado.
3. Integrar clipes ao fluxo existente de narração, legendas e FFmpeg do PurffleShorts; sem fallback pago.
4. Gerar Shorts originais, revisão humana antes de publicar e análise de retenção.

Metodologia: AI Skills (project-kickoff, decision-record, local-workflow-automation, content-production, test-design, task-orchestration, nexus-adaptive-workflow). Referência oficial: https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html

Status: protótipo escrito; execução Godot, qualidade visual e desempenho ainda pendentes. A primeira cena é codificada, não gerada por IA; ainda não há narração, integração ou publicação.

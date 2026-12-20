---
name: "criar-jogo-com-ia"
description: "Planeja e constrói jogos 2D ou 3D com IA: checa a máquina, escolhe ferramentas grátis ou pagas com custo estimado e conduz o fluxo até publicar, sinalizando o que é com o usuário."
---

# Criar jogo com IA

Skill baseada no fluxo "vídeo → jogo" (fio do @xikhar, nov/2026, e o projeto open-source Video2Game de Lovis Odin), generalizada para 2D e 3D, várias câmeras, motores e orçamentos.

Ideia central: **primeiro fixar a referência visual (vídeo ou imagens), depois os agentes constroem o jogo copiando essa referência, em ciclos curtos de jogar → relatar → corrigir.** Comece sempre por um *vertical slice*: uma fase, uma mecânica, jogável de ponta a ponta. Só depois expanda.

A skill tem 7 fases. Não pule fases. Em cada uma, mostre ao usuário o resultado e confirme antes de seguir.

1. Entrevista
2. Checagem da máquina
3. Montagem do fluxo (quais passos existem para este jogo)
4. Escolha de ferramentas e estimativa de custo
5. Divisão de responsabilidades (Claude Code × usuário)
6. Plano escrito e aprovação
7. Execução em ciclos

---

## Regras gerais (valem em todas as fases)

- **Dinheiro:** nunca gere nada pago, assine plano ou compre asset sem confirmação explícita do usuário, com valor estimado. Registre todo gasto em `GASTOS.md`.
- **Chaves de API:** o usuário cria e cola as chaves num arquivo `.env` ele mesmo (ou define variáveis de ambiente). Não peça para colar chaves no chat. Garanta que `.env` está no `.gitignore` antes do primeiro commit.
- **Preços e versões mudam todo mês.** Os valores desta skill são referência de nov/2026. Antes de estimar custo, pesquise o preço atual na página oficial de cada ferramenta escolhida e cite a data.
- **Licença:** antes de usar um asset gerado ou baixado, confirme se o plano/licença permite uso comercial (planos grátis de geradores 3D e de música às vezes não permitem). Registre no manifesto de assets.
- **Escopo:** se o usuário pedir multiplayer online, mundo aberto ou dezenas de fases logo de início, avise que isso multiplica o trabalho e proponha um slice menor primeiro.
- **Idioma:** converse no idioma do usuário.

---

## Fase 1 — Entrevista

Pergunte em blocos curtos (use a ferramenta de perguntas de múltipla escolha quando houver). Obrigatórias:

1. **A ideia em 2–3 frases:** gênero, mecânica principal, o que o jogador faz nos primeiros 30 segundos.
2. **2D ou 3D.**
3. **Câmera:**
   - 3D: primeira pessoa · terceira pessoa (câmera atrás do personagem) · top-down/isométrica · 2.5D (mundo 3D, movimento lateral).
   - 2D: plataforma lateral · top-down · tela fixa (puzzle, cartas) · visual novel.
4. **Plataforma de saída:** navegador (link jogável) · PC (Windows/macOS/Linux, itch.io/Steam) · mobile. Pode ser mais de uma.
5. **Orçamento:** só grátis · até ~US$ 20 · até ~US$ 100 · sem limite definido.
6. **Estilo de arte:** low-poly, pixel art, cartoon, realista, desenhado à mão etc. Pergunte se há imagens de referência.
7. **Experiência do usuário:** nunca programou · já mexeu em algum motor · desenvolvedor. Isso define o quanto explicar e qual motor sugerir.

Opcionais (pergunte se forem relevantes): controles (teclado/mouse, gamepad, toque), áudio (sim/não, música e/ou efeitos), prazo, se já tem algum motor instalado.

**Primeira pessoa:** confirme se o jogador vê alguma parte do próprio corpo (mãos, arma, ferramenta). Se não vê nada, o passo de personagem do jogador some. Avise que **inimigos e NPCs ainda precisam de modelo e animação**: a economia vale só para o personagem controlado.

---

## Fase 2 — Checagem da máquina

Detecte o sistema e rode os comandos correspondentes. Mostre um relatório em tabela: item · encontrado · versão · necessário para · status (ok / falta / opcional).

**Sistema e hardware**

- Windows (PowerShell):
  - `Get-CimInstance Win32_OperatingSystem | Select Caption, Version`
  - `Get-CimInstance Win32_Processor | Select Name, NumberOfCores`
  - `(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB`
  - `Get-CimInstance Win32_VideoController | Select Name, AdapterRAM` (AdapterRAM fica errado acima de 4 GB; se for NVIDIA, prefira `nvidia-smi --query-gpu=name,memory.total --format=csv`)
  - `Get-PSDrive -PSProvider FileSystem`
- macOS: `sw_vers`, `sysctl -n machdep.cpu.brand_string hw.memsize`, `system_profiler SPDisplaysDataType`, `df -h`
- Linux: `uname -a`, `lscpu`, `free -h`, `nvidia-smi` ou `lspci | grep -i vga`, `df -h`

**Ferramentas** (verifique a versão de cada uma; ausência não é erro, só depende do fluxo escolhido)

- `git --version`, `gh --version` (publicação no GitHub Pages)
- `node --version` e `npm --version` (Node 18+ para Three.js, Phaser e vários servidores MCP)
- `python --version` ou `python3 --version` (3.10+ para Blender MCP e pontes do Unreal), `uv --version` (para `uvx blender-mcp`)
- `blender --version` (3.0+; no Windows talvez não esteja no PATH: procure em `C:\Program Files\Blender Foundation\`)
- Motores: Godot (`godot --version`, ou o executável), Unity Hub/Unity 6+, Epic Launcher/Unreal 5.8+
- `claude --version` (versão do Claude Code; dynamic workflows pedem v2.1.154+)

**O que o hardware libera ou bloqueia**

| Recurso | Requisito prático | Se não tiver |
| --- | --- | --- |
| Three.js, Phaser, Godot | Qualquer PC atual com navegador moderno | — |
| Blender para montar cenários | GPU dedicada ajuda, mas não é obrigatória para low-poly | Gerar props por IA 3D na nuvem ou usar packs prontos |
| Unity 6 | PC médio, alguns GB de disco | Godot |
| Unreal Engine 5 | PC forte, GPU dedicada, dezenas de GB de disco (confirme na página da Epic) | Unity ou Godot |
| Gerador 3D local (TRELLIS 2, Hunyuan3D open) | GPU NVIDIA com ~24 GB de VRAM, de preferência Linux | Serviços na nuvem (Tripo, Meshy) |
| Modelos de vídeo/imagem locais | GPU com muita VRAM | APIs na nuvem |

No fim, liste o que falta instalar para o fluxo pretendido e quem instala (ver Fase 5).

---

## Fase 3 — Montagem do fluxo

Monte a lista de passos a partir das respostas. Use esta matriz (✓ = existe, — = pula, ◐ = versão reduzida):

| # | Passo | 2D | 3D 1ª pessoa | 3D 3ª pessoa | 3D top-down / 2.5D |
| --- | --- | --- | --- | --- | --- |
| 1 | Referência visual (vídeo curto ou 3–6 imagens-chave) | ◐ imagens bastam | ✓ | ✓ | ✓ |
| 2 | Guia de estilo (paleta, proporções, 1 imagem "bíblia") | ✓ | ✓ | ✓ | ✓ |
| 3 | Personagem do jogador | sprites + animações quadro a quadro | ◐ só mãos/arma, ou — | modelo 3D + rig + animações | modelo 3D simples + rig |
| 4 | Inimigos / NPCs | sprites | modelo + rig | modelo + rig | modelo + rig |
| 5 | Cenário | tilesets, fundos em camadas (parallax) | props + ambiente 3D (mais detalhe de perto) | props + ambiente 3D | props + ambiente 3D (detalhe visto de cima) |
| 6 | Protótipo jogável no motor (1 fase) | ✓ | ✓ | ✓ | ✓ |
| 7 | Playtest e ajuste de controle/câmera | ✓ | ✓ (sensibilidade do mouse, FOV) | ✓ (colisão da câmera) | ✓ |
| 8 | Arte conceitual das próximas fases | ✓ | ✓ | ✓ | ✓ |
| 9 | Construção das fases + ciclo de bugs | ✓ | ✓ | ✓ | ✓ |
| 10 | Áudio (efeitos e música) | opcional | opcional | opcional | opcional |
| 11 | Interface (menu, HUD, pausa, fim de jogo) | ✓ | ✓ | ✓ | ✓ |
| 12 | Build e publicação | ✓ | ✓ | ✓ | ✓ |

Notas por caminho:

- **2D:** os passos de modelo 3D, rig e Blender somem. O desafio passa a ser **consistência entre quadros de animação**. Gere uma folha de personagem primeiro, depois cada pose usando essa folha como referência; mantenha poucas animações (parado, andar, pular, ataque, dano). Pixel art: gere em resolução maior e reduza com paleta fixa, ou retoque num editor (LibreSprite grátis, Aseprite pago).
- **3D 1ª pessoa:** sem personagem do jogador visível, pule passo 3. Com mãos/arma, gere só esse objeto e anime no código (balanço, recuo). Capriche mais no cenário, que fica perto da câmera.
- **3D 3ª pessoa:** é o caminho completo do fio original: 4 vistas do personagem → modelo 3D → rig → animações (+ física de roupa via código, se quiser).
- **Top-down / isométrico:** modelos podem ter menos detalhe; o que importa é a silhueta vista de cima.
- **Atalho grátis para qualquer caminho:** packs CC0 (Kenney, Poly Haven, Quaternius) no lugar de gerar assets. O Blender MCP já integra o Poly Haven.

Mostre a lista final de passos ao usuário com o motivo de cada um ter entrado ou saído.

---

## Fase 4 — Ferramentas e custo

Para cada passo do fluxo, ofereça **uma opção grátis e uma ou duas pagas**, com recomendação. Filtre pelo orçamento e pela plataforma.

### Motor (decida primeiro: ele define formatos e integrações)

| Motor | 2D/3D | Navegador | PC | Mobile | Integração com Claude Code | Custo |
| --- | --- | --- | --- | --- | --- | --- |
| Three.js | 3D | ✓ (WebGPU) | via empacotador (Electron/Tauri) | — | Nativa: é só código JS. Skill Video2Game pronta | Grátis |
| Phaser / PixiJS | 2D | ✓ | via empacotador | via wrapper | Nativa: só código JS | Grátis |
| Godot 4 | 2D e 3D | ✓ (WebGL2, só GDScript) | ✓ | ✓ | MCP da comunidade (`godot-mcp`, Godot AI). Cenas e scripts em texto | Grátis |
| Unity 6 | 2D e 3D | ✓ (WebGL2, build pesado) | ✓ | ✓ | Plugin oficial da Unity para Claude Code (skills + Unity CLI + MCP) | Grátis até um limite de faturamento; confira os recursos de IA |
| Unreal Engine 5.8 | 3D | ✗ (só Pixel Streaming) | ✓ | ✓ (pesado) | Plugin MCP oficial experimental + pontes da comunidade (`unrealmcp`) | Grátis até um limite de faturamento |

Padrões recomendados:
- Navegador 3D → **Three.js** (+ Video2Game). Navegador 2D → **Phaser**.
- PC/mobile, iniciante → **Godot**. Quem quer motor de mercado → **Unity**. Visual de ponta em PC → **UE5** (só com PC forte).
- Não ofereça UE5 se a plataforma for só navegador.

### Demais passos

| Passo | Grátis | Pago (referência nov/2026, confirme) |
| --- | --- | --- |
| Vídeo de referência | Pular o vídeo e usar 3–6 imagens-chave; cotas grátis de apps de vídeo, se houver | Flux 3 Max no fal (~US$ 10,20/min em 720p), MiniMax H3, Seedance 2.5, Kling, Veo |
| Imagens 2D (estilo, vistas, sprites, conceitos) | Nano Banana 2/Pro na cota grátis do Google AI Studio | GPT Image 2 (API por token ou ChatGPT Plus), Nano Banana Pro pago, Midjourney |
| Imagem → modelo 3D | Plano grátis do Meshy ou do Tripo (confira licença comercial); TRELLIS 2 / Hunyuan3D locais se houver GPU de ~24 GB; packs CC0 | Tripo, Meshy, Hyper3D Rodin; agregadores (3D AI Studio, Scenario) |
| Rig e animações | Mixamo (só humanoides, grátis com conta Adobe); Blender | Rig do Tripo (bípedes e quadrúpedes, ~30 s, GLB/FBX); Cascadeur; AccuRig |
| Cenário / props | Blender + Blender MCP; packs CC0 | Geradores 3D acima |
| Áudio | Packs CC0 (Kenney), freesound.org (licença por arquivo), sfxr/jsfxr para efeitos retrô | Geradores de efeitos e música por IA (confira licença comercial) |
| Construção (agente) | — | Plano pago do Claude (Claude Code; dynamic workflows gastam bem mais tokens) |
| Publicação | GitHub Pages, itch.io (grátis para publicar) | Taxa de publicação da Steam |

### Estimativa de custo

Monte a estimativa por passo:

`custo = nº de gerações previstas × preço unitário × fator de retrabalho`

- Fator de retrabalho: 2 a 3 (gerações descartadas são normais).
- Contagens típicas de um slice: 2–5 vídeos de 10 s; 10–30 imagens; 1 personagem + 2–4 inimigos + 5–15 props em 3D.
- Some o total, mostre faixa mínima–máxima e compare com o orçamento da Fase 1. Se passar, proponha trocar passos pagos por grátis.
- Tokens do Claude: avise que sessões com dynamic workflows consomem muito mais; sugira testar numa tarefa pequena antes.

---

## Fase 5 — Quem faz o quê

Marque cada passo e cada instalação com uma etiqueta e mostre em tabela:

- **[CLAUDE]** o Claude Code faz sozinho.
- **[VOCÊ]** só o usuário pode fazer.
- **[AMBOS]** o usuário destrava, o Claude executa.

**O Claude Code faz diretamente**
- Criar a estrutura do projeto, escrever todo o código, instalar pacotes npm/pip.
- Chamar APIs de geração (fal, OpenAI, Google, Tripo, Meshy) **se** a chave estiver no `.env`, e baixar os resultados.
- Rodar Blender sem interface (`blender -b -P script.py`) para converter, otimizar e exportar modelos; ou operar o Blender aberto via Blender MCP.
- Operar Godot, Unity ou Unreal via MCP/CLI, com o editor aberto e o plugin ativo.
- Subir servidor local, abrir o jogo em navegador headless (Playwright), simular teclas, tirar screenshots e gravar vídeo para comparar com a referência.
- Usar dynamic workflows para construir e verificar fases em paralelo.
- Fazer commit, criar repositório e publicar no GitHub Pages via `gh` (com o usuário já logado).

**Só o usuário faz**
- Criar contas, assinar planos, cadastrar cartão, gerar chaves de API e colocá-las no `.env`.
- Aceitar licenças e termos (Unity, Epic, geradores).
- Instalar programas com instalador gráfico ou login (Unity Hub, Epic Launcher, Blender no Windows, se preferir) e ativar plugins dentro do editor (Blender MCP add-on, plugin MCP do Unreal, plugin/CLI da Unity).
- Usar ferramentas que só têm interface web e nenhuma API (ex.: Mixamo, estúdios web de geradores sem API no plano dele): o Claude dá o passo a passo, o usuário faz upload/download e coloca o arquivo na pasta indicada.
- **Jogar e julgar:** sensação do controle, dificuldade, diversão. Screenshot automatizado não substitui isso.
- Publicar em lojas (itch.io, Steam) com a conta dele.

Sempre que chegar num passo [VOCÊ], pare, explique exatamente o que fazer (com onde clicar e onde salvar o arquivo) e espere a confirmação.

---

## Fase 6 — Plano escrito

Crie no projeto um `PLANO.md` com:
- Resumo do jogo (ideia, 2D/3D, câmera, plataforma, estilo).
- Relatório da máquina e o que falta instalar.
- Lista de passos com ferramenta escolhida, etiqueta [CLAUDE]/[VOCÊ]/[AMBOS] e custo estimado.
- Total estimado vs orçamento.
- Checklist (`- [ ]`) do slice.

Peça aprovação antes de instalar qualquer coisa ou gastar créditos.

Estrutura de pastas padrão:

```
meu-jogo/
  PLANO.md
  GASTOS.md            # data, ferramenta, o que gerou, custo
  .env                 # chaves (fora do git)
  refs/                # vídeo, frames extraídos, guia de estilo
  assets/raw/          # saídas brutas dos geradores
  assets/game/         # assets otimizados que o jogo usa
  assets/manifest.json # por asset: origem, prompt, ferramenta, licença, custo
  src/                 # código do jogo (ou projeto do motor)
  playtests/           # screenshots, gravações, lista de bugs
```

---

## Fase 7 — Execução

Siga o fluxo da Fase 3 com estes cuidados:

**Referência visual (passo 1)**
- Vídeo de 10–15 s, 16:9, câmera estável de jogo, **uma mecânica clara** com ação e consequência visíveis. Evite cortes de câmera.
- Extraia frames (ffmpeg), monte uma folha de contato e uma paleta, e escreva em `refs/ESPEC.md`: câmera, personagem, mecânica, mundo, tratamento visual. É a especificação que todos os agentes leem.
- No caminho Three.js, instale e use o Video2Game, que já faz isso:
  `claude plugin marketplace add lovisdotio/video-to-game`
  `claude plugin install video-to-game@video-to-game`

**Personagem (passo 3, 3D 3ª pessoa)**
- 4 vistas (frente, costas, lados) com fundo neutro e pose em T/A, **sem objetos nas mãos** (o objeto muda entre ângulos; gere-o à parte).
- Vistas → gerador 3D multivista → rig → animações. Formato: **GLB para web, FBX para Unity/Unreal**. Use nomes de ossos compatíveis com o motor.
- Otimize no Blender headless: contagem de polígonos, tamanho de textura, origem no chão.

**Protótipo e playtest (passos 6–7)**
- Uma fase só. Antes de seguir, o usuário joga e aprova controle e câmera.
- O Claude roda também um teste automatizado: abrir o jogo, simular entradas, capturar screenshots e comparar com `refs/`.

**Expansão (passos 8–9)**
- Arte conceitual por fase (até ~8 imagens), sempre com o guia de estilo como referência.
- Use dynamic workflows quando houver várias fases independentes: um agente por fase + agentes verificadores.
- Ciclo: usuário joga → descreve bugs em `playtests/BUGS.md` → agentes corrigem → repetir.

**Publicação (passo 12)**
- Navegador: build estático → GitHub Pages ou itch.io. PC/mobile: build pelo motor, com o usuário publicando na loja.

Ao fim de cada passo: atualize o checklist do `PLANO.md`, registre gastos em `GASTOS.md` e diga em uma linha o que vem a seguir e se é [CLAUDE] ou [VOCÊ].
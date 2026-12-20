# claude-skills

Skills do Claude organizadas em plugins. O repositório é também um **marketplace**: quem o adiciona no Claude instala os plugins por aqui e recebe as atualizações.

## Plugins

| Plugin | Skills | Para quê |
|---|---|---|
| [`estudo-concursos`](plugins/estudo-concursos) | revisao-do-dia, revisao-espacada, questoes-favoritas-tec, resolucao-dos-erros, questoes-concurso, pdf-didatico, destrinchar-matematica | sessão de estudo diária: revisões, questões no estilo da banca com relatório de desempenho e PDFs de resolução dos erros |
| [`ferramentas-de-estudo`](plugins/ferramentas-de-estudo) | study-pdf, prompts-de-estudo, estudo-inteligente | estudar a partir de um PDF, menu de 7 prompts de estudo, sistema NotebookLM + Anki com modo aluno |
| [`dia-a-dia`](plugins/dia-a-dia) | agenda-do-dia, bate-papo | agenda com time-boxing e lembretes; conversa livre com memória |
| [`criar-jogos`](plugins/criar-jogos) | criar-jogo-com-ia | jogos 2D/3D com IA, do planejamento à publicação |

## Como instalar

**No Claude (web ou app):** página Plugins › "Add" › "Add marketplace", informe `gui-s-antunes/claude-skills` e instale os plugins que quiser.

**No Claude Code:**

```
/plugin install estudo-concursos --marketplace gui-s-antunes/claude-skills
```

(Troque `estudo-concursos` pelo plugin que quiser. Em versões antigas do Claude Code: `/plugin marketplace add gui-s-antunes/claude-skills` e depois `/plugin install estudo-concursos@claude-skills`.)

Enquanto o repositório for privado, só quem tiver acesso a ele no GitHub consegue adicionar o marketplace.

## Requisitos de cada plugin

| Plugin | Precisa de |
|---|---|
| estudo-concursos | Google Drive conectado. Opcional: conta no Tec Concursos, extensão Claude in Chrome, app Claude no computador |
| ferramentas-de-estudo | study-pdf e prompts-de-estudo: nada. estudo-inteligente: Windows, Cowork, notebooklm-py e Anki com AnkiConnect |
| dia-a-dia | agenda-do-dia: Google Calendar conectado e uma pasta do computador conectada; lembretes só no Windows. bate-papo: uma pasta do computador conectada (sem ela, conversa sem memória) |
| criar-jogos | nada além do Claude; o resto depende do jogo (a skill checa a máquina) |

Algumas skills citam skills de outros plugins: a prompts-de-estudo oferece mandar tópicos para a `revisao-espacada` (estudo-concursos) e planos para a `agenda-do-dia` (dia-a-dia). Sem esses plugins, ela só deixa de oferecer esses atalhos.

## Dados pessoais

Nenhuma skill guarda dado pessoal no próprio texto. O que é de cada pessoa fica fora do repositório:

- **estudo-concursos:** `estudos-config.json`, no Google Drive de cada um (criado na primeira vez que a skill roda).
- **agenda-do-dia e bate-papo:** arquivos numa pasta do computador de cada um (`perfil.md`, `backlog.json`, `memoria.md` etc.).

O `.gitignore` bloqueia esses arquivos para que não sejam enviados por engano.

## Como manter

- **Este repositório é a versão oficial.** Mudou uma skill? Atualize aqui e suba a `version` no `plugin.json` do plugin e no `.claude-plugin/marketplace.json`, para quem instalou receber a atualização.
- **Uma skill nova** entra no plugin em que ela se encaixa (`plugins/<plugin>/skills/<skill>/SKILL.md`) ou num plugin novo, que precisa ser listado no `marketplace.json`.
- **Antes de cada envio,** confira se não entrou nada pessoal: e-mails, caminhos com o seu usuário, ids de pastas e nomes.
- **Validação:** `claude plugin validate .` na raiz confere o marketplace e os plugins.

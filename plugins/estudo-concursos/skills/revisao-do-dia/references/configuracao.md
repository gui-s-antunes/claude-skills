# Configuração dos estudos (`estudos-config.json`)

Um único arquivo guarda tudo o que é de cada usuário. As quatro skills da sessão de estudo leem o mesmo arquivo: `revisao-do-dia`, `revisao-espacada`, `questoes-favoritas-tec` e `resolucao-dos-erros`. Nenhuma delas guarda pasta, id, caminho, fuso ou banca no próprio texto.

Este arquivo de referência é igual nas quatro skills. Ao mudar um, mude os quatro.

## 1. Carregar

1. **Recebida de outra skill.** Se a `revisao-do-dia` (ou outra skill do conjunto) já passou a configuração, use essa e não leia de novo.
2. **Google Drive.** Carregue o conector do Drive (`mcp__Google_Drive__*`, com ToolSearch) e procure: `search_files` com `title = 'estudos-config.json' and trashed = false`. Baixe com `download_file_content` (vem em base64), decodifique e leia o JSON. Se houver mais de um arquivo com esse nome, use o de `modifiedTime` mais recente e avise uma vez que há cópias sobrando. Guarde o `id` do arquivo e o da pasta onde ele está (é a pasta raiz dos estudos).
3. **Sem conector do Drive.** Avise uma vez e sugira conectar (SearchMcpRegistry → SuggestConnectors). Enquanto isso, se houver uma pasta conectada do computador com `estudos-config.json`, leia de lá. Se não houver, siga com os valores padrão abaixo e diga que a configuração não pôde ser lida.
4. **Arquivo não existe.** Veja "Configuração inicial" (seção 4).

Leia uma vez por conversa e reaproveite. Ao chamar outra skill do conjunto, passe a configuração junto.

## 2. Campos

| Campo | Para que serve | Padrão se faltar |
|---|---|---|
| `versao` | formato do arquivo | `1` |
| `fuso` | define o "hoje" das revisões e as datas dos nomes de arquivo | o fuso da sessão; se não houver, `America/Sao_Paulo` |
| `drive.raiz` | pasta do Meu Drive onde ficam os dados dos estudos | `Claude Estudos` |
| `navegador.preferido` | `chrome` (Claude in Chrome) ou `embutido` (navegador do app Claude) | `chrome` |
| `revisao_espacada.csv_local` | caminho do `revisoes.csv` no computador; `null` = só no Drive | `null` |
| `revisao_espacada.intervalos` | dias das primeiras revisões; depois do último, o intervalo dobra | `[1, 3, 7, 14, 30]` |
| `plataforma` | `null` = não usa site de questões; ou o objeto abaixo | `null` |
| `plataforma.nome` | hoje só `tecconcursos` | — |
| `plataforma.pasta_cadernos.nome` / `.id` | pasta do Tec onde ficam os cadernos de revisão | — |
| `plataforma.nome_caderno` | modelo do nome do caderno | `{materia}: {assunto}` |
| `concurso` | `null` ou `{ "nome": "...", "banca": "..." }`; a banca vira a opção recomendada | `null` |
| `questoes.quantidade_padrao` | questões por assunto sugeridas na revisão do dia | `10` |
| `questoes.formato` | `html` (gera relatório) ou `pdf` | `html` |

Campo ausente usa o padrão: nunca pare por falta de um campo. Valor que não faz sentido (ex.: `plataforma.nome` diferente de `tecconcursos`) → avise em uma linha e trate como `plataforma: null`.

Exemplo:

```json
{
  "versao": 1,
  "fuso": "America/Sao_Paulo",
  "drive": { "raiz": "Claude Estudos" },
  "navegador": { "preferido": "chrome" },
  "revisao_espacada": { "csv_local": null, "intervalos": [1, 3, 7, 14, 30] },
  "plataforma": {
    "nome": "tecconcursos",
    "pasta_cadernos": { "nome": "Minha pasta", "id": "1234567" },
    "nome_caderno": "{materia}: {assunto}"
  },
  "concurso": { "nome": "Nome do concurso", "banca": "Cesgranrio" },
  "questoes": { "quantidade_padrao": 10, "formato": "html" }
}
```

### Endereços do Tec Concursos (montados a partir da configuração)

- Favoritas: `https://www.tecconcursos.com.br/questoes/favoritas`
- Cadernos da pasta: `https://www.tecconcursos.com.br/questoes/pastas/{plataforma.pasta_cadernos.id}`
- Criar caderno na pasta: `https://www.tecconcursos.com.br/questoes/filtrar?idPasta={plataforma.pasta_cadernos.id}`

## 3. Navegador

O site de questões só é aberto quando `plataforma` não é `null`.

| `navegador.preferido` | Como usar |
|---|---|
| `chrome` | Claude in Chrome: carregue a skill `chrome-browser` e as ferramentas numa única ToolSearch (`tabs_context_mcp`, `tabs_create_mcp`, `navigate`, `get_page_text`, `read_page`, `find`, `computer`, `form_input`, `read_network_requests`). Use o Chrome mesmo que o navegador preferido da sessão seja outro: é nele que a pessoa está logada no site. |
| `embutido` | Navegador do app Claude: carregue a skill `built-in-browser` e as ferramentas equivalentes dele (`tabs_context`, `tabs_create`, `navigate`, `get_page_text`, `read_page`, `find`, `computer`, `form_input`, `read_network_requests`). |

- **Chrome não responde** (fechado, extensão desconectada): peça para abrir o Chrome com a extensão e aguarde. Se não der, pergunte se pode usar o navegador embutido só desta vez, lembrando que o login do Tec cai quando ele é usado em outro navegador e será preciso entrar de novo.
- **Login.** Se a página pedir login, peça para a pessoa entrar na aba aberta e avisar "pronto". Nunca digite e-mail, senha nem código. Verificação de robô: ela resolve.
- **No navegador embutido**, se o login tiver caído (a pessoa usou o Tec em outro navegador), diga isso em uma linha ao pedir o login de novo.

## 4. Configuração inicial

Quem faz: a `revisao-do-dia` e a `questoes-favoritas-tec`, quando não acham o arquivo, e qualquer uma das quatro quando a pessoa pede "configurar meus estudos". A `revisao-espacada` e a `resolucao-dos-erros`, chamadas sozinhas, não fazem a configuração inicial: seguem com os padrões e, no fim, dizem em uma linha que "configurar meus estudos" deixa tudo do jeito dela.

Diga em uma linha: "É a primeira vez por aqui: preciso de uma configuração rápida para ajustar a sessão de estudo a você."

**Fuso:** use o da sessão, sem perguntar.

**Rodada 1** — uma única chamada de `AskUserQuestion` com estas 5 perguntas:

1. **Site de questões** — "Você resolve questões no Tec Concursos?" Opções: `Sim, uso o Tec Concursos` (description: "abro seus cadernos e uso suas questões favoritas"), `Não uso` (description: "as questões são geradas só pelo assunto, sem cadernos nem favoritas").
2. **Navegador** — "Se usa o Tec: em qual navegador eu abro o site?" Opções:
   - `Manter o Chrome (Recomendado)` — description: "uso o login que você já tem no Chrome; precisa da extensão Claude in Chrome".
   - `Navegador embutido do app` — description: "o login do Tec cai sempre que você usa o Tec em outro navegador, e aí precisa entrar de novo aqui".
   No texto da pergunta, deixe claro que ela só vale para quem usa o Tec.
3. **Concurso** — `kind: "text"`: "Para qual concurso você está estudando? (pode deixar em branco)".
4. **Banca** — "Qual banca as questões devem imitar por padrão?" Opções: `Cesgranrio` ("5 alternativas A–E"), `CEBRASPE (Certo/Errado)` ("erro anula acerto"), `FGV` ("5 alternativas A–E"), `FCC` ("5 alternativas A–E"). As demais, a pessoa digita.
5. **Onde guardar as revisões** — "Onde guardo a lista de revisões?" Opções: `Só no Google Drive (Recomendado)`, `No Drive e numa pasta do meu computador` (description: "precisa do app Claude aberto no computador").

**Rodada 2** — só o que a rodada 1 abriu:

- **Usa o Tec** → abra o navegador escolhido (seção 3) em `https://www.tecconcursos.com.br/questoes/pastas`, cuide do login e leia as pastas de cadernos com nome e id (o id está no link `/questoes/pastas/<id>`). Se a página não listar as pastas, abra a área de cadernos pelo menu do site. Pergunte com `AskUserQuestion`: "Em qual pasta do Tec ficam (ou vão ficar) os cadernos de revisão?", uma opção por pasta (até 3) e `Vou criar uma pasta nova` (description: "crie no Tec e me diga o nome"). Com mais de 3 pastas, liste todas numeradas numa mensagem e peça o número. Se ela criar uma pasta nova, releia a lista quando ela avisar e pegue o id.
- **Pasta no computador** → com as ferramentas `mcp__remote-devices__` (ou as do Cowork, se a sessão for de lá), proponha `Documentos/Claude/Estudos` e peça acesso com `device_request_folder_access`. O CSV fica em `<pasta>/revisoes.csv`. Sem essas ferramentas, diga que isso precisa do app Claude no computador e siga só com o Drive.

**Gravar:**
1. Garanta a pasta `drive.raiz` no Meu Drive (`search_files` com `title = '<raiz>' and mimeType = 'application/vnd.google-apps.folder' and parentId = 'root'`; crie com `create_file` e `contentMimeType: "application/vnd.google-apps.folder"` se faltar).
2. `create_file` com `title: "estudos-config.json"`, `parentId: <id da raiz>`, `textContent: <JSON>`, `contentMimeType: "application/json"`, `disableConversionToGoogleType: true`.
3. Confirme em uma linha o que ficou configurado e que, para mudar depois, basta pedir "muda minha configuração de estudos".

Respostas puladas ficam com o padrão. Sem resposta nenhuma (a pessoa não está presente), grave os padrões, com `plataforma: null`, e diga isso no resumo.

## 5. Alterar a configuração

Quando a pessoa pedir para mudar algo (ex.: "troca a pasta do Tec", "agora estudo para o concurso X", "usa o navegador embutido"):

1. Carregue o arquivo e mude só os campos pedidos. Para a pasta do Tec, leia as pastas no site, como na rodada 2.
2. O conector não substitui o conteúdo de um arquivo: crie um novo `estudos-config.json` na mesma pasta (como em "Gravar") e mande o antigo para a lixeira com `trash_file` (dá para recuperar por 30 dias).
3. Confirme em uma linha o que mudou.

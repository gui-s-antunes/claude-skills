---
name: questoes-concurso
description: Gera questões inéditas de concurso público a partir de um arquivo enviado pelo usuário (PDF, apostila, lei, slides, texto), no estilo da banca escolhida (CEBRASPE, FGV, FCC, Cesgranrio, Vunesp etc.), com gabarito e resolução comentada, entregando em PDF e/ou em página HTML interativa estilo QConcursos/TecConcursos (riscar alternativas com tesoura, correção, estatísticas, nota líquida do CEBRASPE). Use sempre que o usuário pedir para criar/gerar/elaborar questões, simulado, prova, lista de exercícios ou "questões estilo banca X" a partir de um material, mesmo que não diga "skill" nem o formato.
---

# Gerador de questões de concurso

Transforma um material de estudo enviado pelo usuário em uma prova inédita no estilo de uma banca real, com gabarito e resolução comentada, entregue em PDF e/ou numa página HTML interativa para resolver como no QConcursos/TecConcursos.

A divisão de trabalho é: **você** lê o material e escreve as questões num arquivo JSON; **os scripts** transformam esse JSON em HTML e PDF. Assim o visual e a correção ficam sempre iguais e testados, e seu esforço vai para o que importa — questões boas.

```
questoes-concurso/
├── SKILL.md
├── references/bancas.md          # perfil de cada banca (leia a da banca escolhida)
├── assets/prova_template.html    # página interativa (não edite à mão; o script injeta os dados)
└── scripts/
    ├── validar_prova.py          # confere o JSON antes de renderizar
    ├── gerar_html.py             # JSON -> HTML interativo
    └── gerar_pdf.py              # JSON -> PDF (questões, gabarito, resolução comentada)
```

`SKILL_DIR` abaixo é a pasta onde este SKILL.md está.

---

## Passo 1 — Conferir e ler o material

A origem das questões é sempre um arquivo do usuário. Se nenhum arquivo foi anexado, peça que ele envie (PDF, DOCX, TXT, imagem, slides) e pare aqui — não invente conteúdo a partir de conhecimento geral, porque o valor da skill é cobrar *o que está no material dele*.

Leia o arquivo inteiro antes de perguntar qualquer coisa (use as skills `file-reading` / `pdf-reading` se o conteúdo não estiver no contexto). Enquanto lê, monte uma lista dos **assuntos/capítulos** que o material cobre (títulos, seções, artigos de lei agrupados por tema). Essa lista vira as opções da pergunta de escopo — o usuário escolhe entre assuntos reais do arquivo dele, em vez de ter que digitar.

## Passo 2 — Perguntar ao usuário

Faça as perguntas numa única chamada de `AskUserQuestion` (se a ferramenta não existir, pergunte em texto, numerado). O usuário pode sempre digitar "Outro".

1. **Escopo** — "Gerar questões de todo o arquivo ou de um assunto específico?" Opções: `Todo o arquivo` + até 3 assuntos principais que você encontrou (o usuário pode digitar outro). Se o material tiver muitos assuntos, use `multiSelect: true`.
2. **Banca** — "Qual a banca do concurso?" Opções: `CEBRASPE (Certo/Errado)`, `FGV`, `FCC`, `Cesgranrio` (as demais o usuário digita: Vunesp, IBFC, Quadrix, AOCP, IDECAN, Consulplan, Fundatec…). Se o material ou a conversa já indicarem o concurso (ex.: edital da Petrobras → Cesgranrio), coloque essa banca primeiro com "(Recomendado)".
3. **Quantidade** — "Quantas questões?" Opções: `10`, `20`, `30`, `50`.
4. **Formato** — "Em qual formato você quer receber?" `multiSelect: true`, opções: `HTML interativo (resolver online, estilo QConcursos)` e `PDF (para imprimir)`.

Se a resposta de escopo for vaga ("a parte de licitações"), confirme o recorte rapidamente só se houver ambiguidade real; caso contrário siga. Se o usuário já respondeu algo no próprio pedido ("20 questões FGV em PDF"), não pergunte de novo — pergunte só o que falta.

Se o recorte escolhido tiver conteúdo pouco para a quantidade pedida (ex.: 50 questões de 2 páginas), avise numa linha e proponha um número viável ou aceitar questões que cobrem o mesmo ponto por ângulos diferentes.

## Passo 3 — Estudar a banca

Leia em `references/bancas.md` a seção da banca escolhida: tipo de item, número de alternativas, sistema de pontuação, extensão dos enunciados, pegadinhas típicas e vocabulário. Banca não listada: use o perfil "Banca não listada" do arquivo e, se tiver WebSearch, faça uma busca rápida por "prova [banca] [ano recente] questões" para confirmar número de alternativas e estilo.

Decida aqui o `tipo` (`multipla_escolha` ou `certo_errado`) e a `pontuacao`:
- CEBRASPE (e Quadrix quando C/E): `{"acerto": 1, "erro": -1, "branco": 0}` — um erro anula um acerto, e deixar em branco é estratégia legítima.
- Demais bancas: `{"acerto": 1, "erro": 0, "branco": 0}`.
Se o usuário mencionar outro critério do edital (ex.: "cada 4 erradas anula uma certa" → `erro: -0.25`), use-o.

## Passo 4 — Elaborar as questões

Escreva questões que pareçam ter saído de uma prova real daquela banca e que cobrem **o conteúdo do material**. Cada uma deve ter exatamente uma resposta defensável com base no arquivo.

O que separa uma questão boa de uma ruim:

- **Fidelidade ao material.** A resposta correta precisa ser sustentada pelo texto enviado. Se o material e o seu conhecimento divergirem (ex.: lei desatualizada), siga o material e mencione a divergência no comentário — o usuário estuda por aquele material.
- **Distratores plausíveis.** Alternativas erradas devem ser erros que um candidato realmente cometeria: troca de prazos e números, inversão de regra e exceção, competência do órgão errado, conceito vizinho, generalização indevida ("sempre", "somente"), meia-verdade. Nada de alternativa absurda que ninguém marcaria.
- **Uma única correta.** Releia cada questão perguntando "um examinador conseguiria defender outra alternativa num recurso?". Se sim, reescreva.
- **Variedade cognitiva.** Misture lembrança literal, compreensão, aplicação a caso concreto (situação-problema com personagens) e análise de assertivas (I, II, III), na proporção que a banca usa.
- **Distribuição do gabarito.** Em múltipla escolha, espalhe as letras corretas de forma aproximadamente uniforme e sem padrões (evite A, B, C, D, E em sequência). Em Certo/Errado, mire em algo entre 40% e 60% de itens Certos.
- **Cobertura.** Distribua as questões pelos assuntos do recorte proporcionalmente à importância de cada um no material; não concentre tudo nas primeiras páginas.
- **Sem vícios de prova amadora:** evite "todas as anteriores"/"nenhuma das anteriores" (salvo banca que use), alternativa correta visivelmente mais longa, pistas gramaticais entre enunciado e alternativa, e negações duplas.

**Resolução comentada** (campo `comentario`): escreva como um bom professor de cursinho. Diga qual é a resposta e por quê, apontando o trecho/artigo/seção do material que fundamenta; depois explique **por que cada alternativa errada está errada** (ou, em C/E, onde exatamente está o erro do item ou por que ele está certo). Feche, quando útil, com uma dica de prova ("a banca adora trocar 'poderá' por 'deverá'…"). Para múltipla escolha preencha também `comentarios_alternativas` com uma frase por letra — a página HTML mostra isso ao lado de cada alternativa após a correção.

Para provas grandes (30+ questões), escreva o JSON em lotes (ex.: 10 por vez, acrescentando ao arquivo) para não perder qualidade no fim.

### Formato do JSON

Salve em `prova.json` no diretório de trabalho:

```json
{
  "titulo": "Simulado — Direito Administrativo: Licitações",
  "banca": "FGV",
  "orgao": "",
  "cargo": "",
  "fonte": "Apostila_Lei14133.pdf (capítulos 2 a 4)",
  "tipo": "multipla_escolha",
  "pontuacao": {"acerto": 1, "erro": 0, "branco": 0},
  "instrucoes": "",
  "questoes": [
    {
      "numero": 1,
      "assunto": "Modalidades de licitação",
      "texto_base": "",
      "enunciado": "De acordo com a Lei nº 14.133/2021, ...",
      "alternativas": [
        {"letra": "A", "texto": "..."},
        {"letra": "B", "texto": "..."},
        {"letra": "C", "texto": "..."},
        {"letra": "D", "texto": "..."},
        {"letra": "E", "texto": "..."}
      ],
      "gabarito": "C",
      "comentario": "Gabarito: C. O art. 28 ... A alternativa A erra ao ...",
      "comentarios_alternativas": {"A": "Errada: ...", "B": "Errada: ...", "C": "Correta: ...", "D": "Errada: ...", "E": "Errada: ..."}
    }
  ]
}
```

- Em `certo_errado`, omita `alternativas` e `comentarios_alternativas`; `gabarito` é `"C"` ou `"E"`. O `enunciado` é a afirmação a ser julgada. Vários itens podem compartilhar o mesmo `texto_base` (situação hipotética), como a CEBRASPE faz.
- `orgao`, `cargo`, `instrucoes` e `texto_base` são opcionais (string vazia se não houver).
- Texto aceita formatação leve: quebra de linha com `\n`, **negrito** com `**...**` e *itálico* com `*...*`. Não use HTML.
- Assertivas numeradas (I, II, III) vão no `enunciado`, uma por linha.

## Passo 5 — Validar

```bash
python3 SKILL_DIR/scripts/validar_prova.py prova.json
```

O validador confere estrutura, gabaritos válidos, número de alternativas coerente, e mostra a distribuição do gabarito e dos assuntos. Corrija qualquer erro; se avisar de distribuição desequilibrada, reequilibre (trocando a posição da alternativa correta e ajustando `gabarito` e `comentarios_alternativas` juntos).

Antes de renderizar, faça uma revisão final de conteúdo: releia o gabarito de cada questão contra o material. Um gabarito errado é o pior defeito possível numa ferramenta de estudo — o usuário vai aprender a coisa errada.

## Passo 6 — Gerar os arquivos

Use um nome de arquivo descritivo (ex.: `simulado_fgv_licitacoes`).

```bash
# HTML interativo
python3 SKILL_DIR/scripts/gerar_html.py prova.json simulado_fgv_licitacoes.html

# PDF: questões, depois gabarito, depois resolução comentada
pip install reportlab --break-system-packages -q 2>/dev/null
python3 SKILL_DIR/scripts/gerar_pdf.py prova.json simulado_fgv_licitacoes.pdf
```

Confira o PDF abrindo algumas páginas (por exemplo, convertendo uma página em imagem) para garantir que acentos e quebras saíram corretos.

A página HTML já traz, sem nada a configurar:
- marcar resposta clicando na alternativa; **tesoura** ✂ ao lado de cada alternativa para riscá-la (clicar de novo desfaz);
- botão "Limpar" para deixar a questão em branco;
- modo de correção **ao final** (padrão) ou **imediata** (botão "Responder" em cada questão, como no QConcursos);
- mapa de questões navegável e cronômetro;
- ao finalizar: cada questão mostra Acertou/Errou/Em branco, a correta em verde, a marcada errada em vermelho e a resolução comentada;
- **estatísticas**: acertos em fração e porcentagem, erros, em branco, aproveitamento das respondidas, desempenho por assunto e, quando a prova tem penalidade (`erro` < 0, ex.: CEBRASPE), a **nota líquida** (certas − erradas) e a porcentagem sobre a nota máxima;
- filtros (todas / erradas / certas / em branco), "Refazer prova" e progresso salvo no navegador.

## Passo 7 — Entregar

Envie os arquivos com `SendUserFile` (o HTML com `display: "render"` para abrir já interativo). Se a sessão tiver a ferramenta `Artifact`, você também pode publicar o HTML como artefato para o usuário ter um link e resolver pelo celular — ofereça em uma linha em vez de fazer sem perguntar.

Na mensagem final, seja breve: quantas questões, banca, recorte usado e, se for C/E, lembre que a página calcula a nota líquida. Não repita as questões nem o gabarito no chat — eles estão nos arquivos. Uma sugestão natural de próximo passo: gerar mais um lote focado nos assuntos em que ele errar mais.

---
name: study-pdf
description: >
  Use this skill whenever the user uploads or mentions a PDF that they want to study, learn from, understand, or review. Triggers include: "quero estudar esse PDF", "me ajude a aprender esse conteúdo", "resumo desse artigo", "flashcards desse material", "quiz sobre esse texto", or any time a PDF is sent alongside study intent. Also triggers when the user says "me explica esse material", "vamos estudar juntos", or sends a PDF without explanation (assume study intent by default). This skill automatically runs the full study pipeline — diagnostic, structured summary, concept map, flashcards, and interactive quiz — without waiting for the user to ask for each part.
---

# Study PDF Skill

Transforma qualquer PDF acadêmico em uma sessão de estudo completa, automaticamente.

## Quando usar

Sempre que o usuário enviar um PDF com intenção de aprender — artigo científico, capítulo de livro, apostila, paper, etc.

---

## Pipeline de Execução (sempre automático, sempre nessa ordem)

Execute todas as etapas abaixo sem pedir confirmação, com uma única exceção: a Etapa 0 sempre pergunta ao usuário qual o escopo do estudo antes de prosseguir. Depois que o usuário responder a essa pergunta, siga o resto do pipeline sem novas confirmações. Só interrompa de novo se o PDF for ilegível.

---

### Etapa 0 — Escopo do Estudo

Antes de ler o conteúdo a fundo, abra o PDF apenas o suficiente para identificar o número total de páginas e, se possível, o título do documento.

Pergunte ao usuário, em uma única mensagem curta:

```
📖 [Título do documento] tem [N] páginas. Quer estudar o documento completo ou só até uma página/seção específica?
```

- Se o usuário responder com um número de página, intervalo (ex: "até a página 20", "capítulo 1 a 3") ou seção, restrinja **todas** as etapas seguintes (resumo, mapa, flashcards, quiz) a esse trecho. Trate o conteúdo fora do intervalo como inexistente — não o resuma, não gere flashcards ou questões sobre ele.
- Se o usuário responder algo como "tudo", "completo", "pode seguir" ou qualquer confirmação genérica, estude o documento inteiro.
- Não prossiga para a Etapa 1 até obter essa resposta. Essa é a única pausa do pipeline.

**Exceção:** se o PDF tiver poucas páginas (até ~15) e for evidentemente um documento curto e coeso (ex: um único artigo curto, um post, uma ficha), pule a pergunta e estude o documento completo direto — perguntar nesse caso só adiciona fricção sem necessidade.

---

### Etapa 1 — Diagnóstico do PDF

Antes de qualquer coisa, leia o skill de leitura de PDF em `/mnt/skills/public/pdf-reading/SKILL.md` e aplique a estratégia de leitura correta ao trecho definido na Etapa 0.

Determine:
- Tipo de documento (artigo empírico, revisão de literatura, livro didático, capítulo, ensaio teórico)
- Número de páginas e densidade do conteúdo (considerando só o trecho escolhido)
- Se há imagens, tabelas, figuras ou fórmulas relevantes (rasterize as páginas pertinentes)
- Nível de complexidade (introdutório, intermediário, avançado)

Não exiba o diagnóstico ao usuário. Use para calibrar a profundidade das próximas etapas.

---

### Etapa 2 — Resumo Estruturado

**Objetivo:** Compreensão, não memorização.

Apresente com o cabeçalho:
```
## 📄 Resumo: [Título do documento]
**Tipo:** [tipo de documento] | **Complexidade:** [nível] | **Páginas lidas:** [N]
```

Estrutura do resumo:
1. **Contexto e problema** — Qual é a questão central? Por que ela importa?
2. **Argumentos / contribuições principais** — 3 a 6 pontos, em prosa, não em lista seca. Para cada ponto, explique *por quê* ele importa, não apenas *o que* diz.
3. **Conceitos-chave** — Liste em negrito os termos técnicos centrais com uma definição contextualizada (1–2 frases cada).
4. **Conclusão / implicações** — O que o texto conclui? Quais as implicações práticas ou teóricas?
5. **Lacunas ou limitações mencionadas** (se houver) — Ajuda a pensar criticamente.

**Regras:**
- Priorize síntese sobre transcrição. Nunca copie frases inteiras do PDF.
- Use linguagem acessível, mas não simplifique demais conceitos técnicos — defina-os.
- Comprimento: proporcional ao documento. Artigo curto (~10 páginas) → resumo de ~400–600 palavras. Livro/capítulo longo → até ~900 palavras.

---

### Etapa 3 — Mapa Conceitual

**Objetivo:** Mostrar as relações entre as ideias, não apenas listá-las.

Apresente com o cabeçalho:
```
## 🗺️ Mapa Conceitual
```

Use um diagrama visual gerado com o Visualizer (ferramenta `show_widget`). O mapa deve:
- Ter o conceito central no meio
- Mostrar conceitos secundários conectados ao central com setas rotuladas (ex: "causa", "define", "contrasta com", "fundamenta")
- Ter no máximo 3 níveis de profundidade para não ficar confuso
- Usar cores diferentes para categorias distintas de conceitos (ex: teórico vs. empírico, causa vs. efeito)

Se o documento for muito simples (menos de 5 conceitos distintos), substitua o mapa por uma tabela comparativa ou uma sequência causal em texto.

---

### Etapa 4 — Flashcards

**Objetivo:** Solidificar compreensão via recuperação ativa.

Apresente com o cabeçalho:
```
## 🃏 Flashcards ([N] cards)
```

Gere entre 6 e 12 flashcards, dependendo da densidade do conteúdo.

Formato de cada card:
```
**Card N**
❓ [Pergunta]
💡 [Resposta]
```

**Regras de qualidade dos flashcards:**
- Priorize perguntas de **"por quê"** e **"como"** sobre perguntas de **"o quê"** — ex: "Por que X leva a Y?" é melhor que "O que é X?"
- Uma ideia por card — nunca agrupe conceitos distintos
- A resposta deve ser completa o suficiente para estudar sem o PDF, mas concisa (2–4 frases)
- Inclua pelo menos 2 cards que conectem conceitos entre si (relações causais, contrastes, complementaridades)
- Evite perguntas cujas respostas sejam trivialmente óbvias pelo enunciado

---

### Etapa 5 — Quiz Interativo

**Objetivo:** Aplicação e verificação de compreensão.

Apresente com o cabeçalho:
```
## 🧠 Quiz: [Título do documento]
*Responda as questões abaixo. Ao final, informe suas respostas e darei o gabarito comentado.*
```

Gere 5 questões de múltipla escolha (4 alternativas cada).

**Regras de qualidade das questões:**
- Pelo menos 2 questões devem exigir **aplicação ou análise**, não apenas recall (ex: "Dado o cenário X, qual seria a consequência segundo o argumento do texto?")
- Os distratores (alternativas erradas) devem ser plausíveis — não óbvios
- Evite questões do tipo "Qual das opções abaixo NÃO é mencionada no texto"
- Varie o nível de dificuldade: 2 fáceis, 2 médias, 1 difícil

**Formato de cada questão:**
```
**Q[N].** [Enunciado da questão]
a) [opção]
b) [opção]
c) [opção]
d) [opção]
```

Não revele as respostas ainda. Aguarde o usuário responder.

---

### Etapa 6 — Gabarito Comentado (só quando o usuário responder)

Quando o usuário enviar as respostas:

```
## ✅ Gabarito Comentado
```

Para cada questão:
- Indique se acertou ou errou
- Dê a resposta correta
- Explique **por que** a resposta correta está certa (em 2–4 f
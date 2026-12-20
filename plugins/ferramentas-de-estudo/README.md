# Ferramentas de estudo

| Skill | O que faz |
|---|---|
| `study-pdf` | transforma um PDF numa sessão de estudo: resumo, mapa conceitual, flashcards e quiz |
| `prompts-de-estudo` | menu de 7 modos de estudo (explicação simples, resumo, simulado, revisão ativa, plano de 7 dias, o que mais cai, tutor) |
| `estudo-inteligente` | projetos de estudo com NotebookLM + Anki: verticaliza o edital, gera materiais por tópico, importa flashcards e conduz o modo aluno |

Requisitos da `estudo-inteligente`: Windows, Cowork, `notebooklm-py` instalado e logado, e Anki com AnkiConnect para os flashcards. A biblioteca `notebooklm-py` não é oficial e pode parar de funcionar sem aviso.

## Instalar

No Claude: página Plugins › "Add" › "Add marketplace" › `gui-s-antunes/claude-skills`. No Claude Code:

```
/plugin install ferramentas-de-estudo --marketplace gui-s-antunes/claude-skills
```

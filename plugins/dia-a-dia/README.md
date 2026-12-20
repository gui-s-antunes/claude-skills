# Dia a dia

| Skill | O que faz |
|---|---|
| `agenda-do-dia` | recebe tarefas soltas, estima a duração, encaixa no dia respeitando a sua rotina e energia, publica no Google Calendar e avisa antes de cada bloco (lembretes no Windows e no celular, pelo Calendar) |
| `bate-papo` | conversa livre, com uma memória própria dos assuntos que engataram e dos ganchos para retomar |

Os dados ficam numa pasta do seu computador conectada ao Claude. Na primeira vez, cada skill pergunta onde guardar (sugere `Documentos\Claude\Skills\<skill>`).

Requisitos: Google Calendar conectado (agenda); notificações no computador só no Windows.

## Instalar

No Claude: página Plugins › "Add" › "Add marketplace" › `gui-s-antunes/claude-skills`. No Claude Code:

```
/plugin install dia-a-dia --marketplace gui-s-antunes/claude-skills
```

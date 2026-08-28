"""Traduz frontmatter de agente isolado de produto do formato Claude
(`tools:` string separada por virgula, ja usado hoje em
template/.claude/agents/*.md) pro formato Copilot (`tools: [...]` com
colchetes, mesmo formato que agent/*.agent.md ja usa). Serve so a
Camada 2, o ramo `cliente == 'copilot'` de instalar.py (Camada 1) nao
importa este modulo e permanece intocado, ver item 2 do Plano de
correcao de SPEC-062.

Tabela de mapeamento fechada durante a implementacao de SPEC-062, contra
duas fontes, a doc oficial atual de subagents do VS Code (exemplo literal
`tools: ['agent', 'read', 'search', 'edit']`, pagina
code.visualstudio.com/docs/agents/run/subagents) e o comportamento ja em
producao dos seis `agent/*.agent.md` da Fabrica ('execute' ja comprovado
real pra comando de shell, SPEC-057). A doc oficial confirma que "VS Code
maps Claude-specific tool names to the corresponding VS Code tools" mas
nao publica uma tabela completa e literal, ver Limites de SPEC-062.
"""
import re

TOOLS_CLAUDE_PARA_VSCODE = {
    "read": "read",
    "grep": "search",
    "glob": "search",
    "bash": "execute",
    "write": "edit",
}


def tools_claude_para_lista(tools_claude: str) -> list[str]:
    """'Read, Grep, Glob, Bash, Write' -> ['read', 'search', 'execute', 'edit']
    Mapeamento de nome de ferramenta Claude pra nome VS Code, tabela unica
    em TOOLS_CLAUDE_PARA_VSCODE acima. Grep e Glob colapsam no mesmo
    'search', a lista de saida nao duplica, preserva a ordem de primeira
    ocorrencia.
    """
    vistos = []
    for nome in tools_claude.split(","):
        nome = nome.strip().lower()
        if not nome:
            continue
        mapeado = TOOLS_CLAUDE_PARA_VSCODE.get(nome, nome)
        if mapeado not in vistos:
            vistos.append(mapeado)
    return vistos


def traduzir_agente_isolado_para_copilot(content: str, *, delega_de_verdade: bool) -> str:
    """Recebe o conteudo de um agente isolado em formato Claude
    (`tools:` string sem colchetes, `disable-model-invocation` ja
    presente hoje nesses tres arquivos-fonte) e devolve o conteudo em
    formato Copilot, `tools: [...]` com colchetes, `agent` incluso so se
    delega_de_verdade, `user-invocable` adicionado. disable-model-invocation
    e preservado exatamente como veio do fonte, sem recalculo. Corpo do
    agente, fora do frontmatter, sai identico ao fonte.
    """
    m = re.search(r"^tools:\s*(.+)$", content, re.MULTILINE)
    if m is None:
        raise ValueError("agente isolado sem linha tools no frontmatter")

    lista = tools_claude_para_lista(m.group(1))
    if delega_de_verdade and "agent" not in lista:
        lista.append("agent")

    nova_linha_tools = "tools: [" + ", ".join(f"'{item}'" for item in lista) + "]"
    content = content[: m.start()] + nova_linha_tools + content[m.end():]

    if not re.search(r"^user-invocable:", content, re.MULTILINE):
        content = re.sub(
            r"^(disable-model-invocation:\s*(?:true|false)\s*)$",
            r"\1\nuser-invocable: true",
            content,
            count=1,
            flags=re.MULTILINE,
        )

    return content

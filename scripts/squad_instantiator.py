import os
import sys
import json
import shutil
import argparse
import re

from formato_cliente_adapter import traduzir_agente_isolado_para_copilot

# Os tres agentes isolados de produto que uma skill lancadora delega de
# verdade, ver item 3 do Plano de correcao de SPEC-062. Mesmo padrao de
# nome que AGENTES_QUE_DELEGAM_VIA_SUBAGENTE_REAL ja usa em instalar.py.
AGENTES_ISOLADOS_QUE_DELEGAM = {
    "agente-vic-reviewer",
    "agente-vic-qa",
    "agente-vic-reviewer-guardrails",
}


def _materializar_agentes_isolados_copilot(target_dir: str, formato_cliente: str) -> None:
    """Materializacao condicional de agente isolado pro Copilot. So roda se
    'copilot' estiver entre os formatos pedidos. .claude/agents/*.md
    continua sendo copiado sempre, sem condicao, e permanece a fonte de
    verdade pro lado Claude e pra propria traducao abaixo. Ramo else
    REMOVE a materializacao Copilot de execucao anterior, achado real da
    revisao adversarial de SPEC-062, sem isso uma reinstanciacao que tira
    'copilot' dos formatos deixa .github/agents/*.agent.md orfao,
    apontando pra um mecanismo que a propria squad nao pede mais.
    """
    formatos = {f.strip() for f in formato_cliente.split(",") if f.strip()}
    agents_claude_dir = os.path.join(target_dir, ".claude", "agents")
    agents_copilot_dir = os.path.join(target_dir, ".github", "agents")
    if "copilot" in formatos:
        if os.path.isdir(agents_claude_dir):
            os.makedirs(agents_copilot_dir, exist_ok=True)
            for nome in AGENTES_ISOLADOS_QUE_DELEGAM:
                origem = os.path.join(agents_claude_dir, f"{nome}.md")
                if not os.path.isfile(origem):
                    continue
                with open(origem, "r", encoding="utf-8") as f:
                    conteudo = f.read()
                delega_de_verdade = True  # os tres em AGENTES_ISOLADOS_QUE_DELEGAM ja sao, por definicao, os que uma skill lancadora chama
                convertido = traduzir_agente_isolado_para_copilot(conteudo, delega_de_verdade=delega_de_verdade)
                destino = os.path.join(agents_copilot_dir, f"{nome}.agent.md")
                with open(destino, "w", encoding="utf-8") as f:
                    f.write(convertido)
                print(f"Agente isolado {nome} traduzido para Copilot em {destino}")
        else:
            print(f"AVISO: {agents_claude_dir} nao existe, materializacao Copilot dos agentes isolados pulada.", file=sys.stderr)
    elif os.path.isdir(agents_copilot_dir):
        # 'copilot' saiu dos formatos pedidos nesta execucao. Remove so os
        # tres arquivos que este passo escreve, nunca a pasta inteira, outro
        # agente customizado do operador pode morar no mesmo .github/agents/.
        for nome in AGENTES_ISOLADOS_QUE_DELEGAM:
            orfao = os.path.join(agents_copilot_dir, f"{nome}.agent.md")
            if os.path.isfile(orfao):
                os.remove(orfao)
                print(f"Removido {orfao}, 'copilot' nao esta mais entre os formatos pedidos.")

def _remover_entradas_dominios(conteudo: str, caminhos_a_remover: set) -> str:
    """Remove do bloco `dominios:` de DOMINIOS.yaml todo item de lista cujo
    campo `caminho` bate com um dos valores em `caminhos_a_remover`.

    Cada item comeca numa linha `  - caminho: <valor>`, indentacao de dois
    espacos, e continua enquanto as linhas seguintes forem continuacao do
    mesmo item, indentacao de quatro espacos ou mais sem comecar novo item
    de lista. Texto puro, nunca parse e re-dump de YAML, pra nao arriscar
    reformatar comentario nem espacamento do arquivo real, mesmo cuidado
    que squad_instantiator.py ja tem em outros lugares deste arquivo.
    """
    linhas = conteudo.splitlines(keepends=True)
    resultado = []
    i = 0
    while i < len(linhas):
        linha = linhas[i]
        stripped = linha.strip()
        remove_este = linha.startswith("  - ") and any(
            stripped == f"- caminho: {caminho}" for caminho in caminhos_a_remover
        )
        if remove_este:
            i += 1
            while i < len(linhas) and linhas[i].startswith("    ") and not linhas[i].startswith("  - "):
                i += 1
            continue
        resultado.append(linha)
        i += 1
    return "".join(resultado)


RE_IF_HUB = re.compile(r"\{\{#if_hub\}\}(.*?)(?:\{\{else\}\}(.*?))?\{\{/if_hub\}\}", re.DOTALL)

MARCADOR_ABERTURA = "{{#if_hub}}"
MARCADOR_ELSE = "{{else}}"
MARCADOR_FECHAMENTO = "{{/if_hub}}"
RE_MARCADOR_IF_HUB = re.compile(
    "|".join(re.escape(m) for m in (MARCADOR_ABERTURA, MARCADOR_ELSE, MARCADOR_FECHAMENTO))
)


def _validar_marcadores_if_hub(conteudo: str, identificador: str) -> None:
    """Achado real em revisao, RE_IF_HUB sozinha nao prova balanceamento.
    Ela e uma unica regex DOTALL nao gulosa, casando da abertura ate o
    PROXIMO `{{/if_hub}}` que aparecer no arquivo. Se um bloco perde o
    proprio fechamento por erro de edicao, a regex nao erra, ela caca o
    fechamento de um SEGUNDO bloco mais abaixo e funde os dois num
    casamento so, apagando em silencio o paragrafo do bloco 1 inteiro mais
    o texto entre os dois blocos, sem nenhum token orfao sobrando pro
    checador do fim da instanciacao pegar. Exposicao real, nao teorica,
    varios arquivos do template ja tem mais de um bloco `{{#if_hub}}`
    independente hoje.

    Maquina de estado sequencial, roda ANTES de qualquer resolucao de
    bloco ou substituicao de variavel. Varre os tres marcadores na ordem
    em que aparecem no texto e exige abertura, no maximo um `{{else}}`,
    fechamento, antes do proximo `{{#if_hub}}` poder abrir. Sem suporte a
    aninhamento, nenhum uso real neste template precisa disso. Qualquer
    violacao de ordem, abertura duplicada sem fechamento previo, `{{else}}`
    ou `{{/if_hub}}` sem abertura pendente, ou bloco pendente no fim do
    arquivo, estoura ValueError citando o identificador do arquivo e a
    linha, antes de deixar a regex de resolucao rodar.
    """
    aberto_na_linha = None
    teve_else = False
    for match in RE_MARCADOR_IF_HUB.finditer(conteudo):
        marcador = match.group(0)
        linha = conteudo.count("\n", 0, match.start()) + 1
        if marcador == MARCADOR_ABERTURA:
            if aberto_na_linha is not None:
                raise ValueError(
                    f"{identificador}:{linha} {MARCADOR_ABERTURA} abre um bloco novo antes do "
                    f"bloco aberto na linha {aberto_na_linha} fechar. Aninhamento de bloco "
                    "condicional nao e suportado."
                )
            aberto_na_linha = linha
            teve_else = False
        elif marcador == MARCADOR_ELSE:
            if aberto_na_linha is None:
                raise ValueError(
                    f"{identificador}:{linha} {MARCADOR_ELSE} sem {MARCADOR_ABERTURA} "
                    "correspondente aberto antes dele."
                )
            if teve_else:
                raise ValueError(
                    f"{identificador}:{linha} segundo {MARCADOR_ELSE} no mesmo bloco, bloco "
                    f"aberto na linha {aberto_na_linha} aceita no maximo um."
                )
            teve_else = True
        elif marcador == MARCADOR_FECHAMENTO:
            if aberto_na_linha is None:
                raise ValueError(
                    f"{identificador}:{linha} {MARCADOR_FECHAMENTO} sem {MARCADOR_ABERTURA} "
                    "correspondente aberto antes dele."
                )
            aberto_na_linha = None
            teve_else = False
    if aberto_na_linha is not None:
        raise ValueError(
            f"{identificador}:{aberto_na_linha} bloco {MARCADOR_ABERTURA} nunca fechado com "
            f"{MARCADOR_FECHAMENTO} ate o fim do arquivo."
        )


def _resolver_condicionais_hub(conteudo: str, eh_hub: bool) -> str:
    """SPEC-038, Fluxo 1, correcao de rumo. A squad nasce sempre completa,
    nenhuma persona nuclear e amputada por topologia, decisao do dono do
    repositorio. A causa raiz do lockstep quebrado com checar_pontos era
    prosa de persona prometer incondicionalmente `{{DIR_SRC}}`/`{{DIR_TESTS}}`
    quando o instanciador ja deixava de criar as duas pastas pra hub.
    Resolve blocos `{{#if_hub}}texto hub{{else}}texto unico{{/if_hub}}`
    ANTES da substituicao padrao de variaveis, pra que a prosa final so
    prometa caminho que vai existir de verdade no alvo. Bloco `{{else}}` e
    opcional, sem ele o ramo unico vira texto vazio. Nao suporta blocos
    aninhados, nenhum uso real neste template precisa disso.

    Chame `_validar_marcadores_if_hub` antes desta funcao. Esta funcao
    sozinha nao prova balanceamento, ver o achado documentado la, ela so
    resolve o que a regex conseguir casar, correto quando os marcadores ja
    foram validados par a par, silenciosamente errado quando nao foram.
    """

    def _resolver(match: re.Match) -> str:
        bloco_hub = match.group(1)
        bloco_else = match.group(2) if match.group(2) is not None else ""
        return bloco_hub if eh_hub else bloco_else

    return RE_IF_HUB.sub(_resolver, conteudo)


def _remover_dominios_de_src_e_tests(target_dir: str, variables: dict) -> None:
    """SPEC-038, Fluxo 1. Chamada so quando topologia e hub, depois da
    substituicao de variaveis ja ter acontecido. Sem isso, DOMINIOS.yaml
    de um hub apontaria pra DIR_SRC e DIR_TESTS que nunca existem no
    disco, e squad_validator.py, checar_dominios, falharia com "caminho
    inexistente" pro proprio hub recem instanciado.
    """
    caminho_relativo = variables.get("{{PATH_DOMINIOS}}", ".squad/management/DOMINIOS.yaml")
    dominios_path = os.path.join(target_dir, caminho_relativo)
    if not os.path.isfile(dominios_path):
        return
    caminhos_a_remover = {
        variables[chave] for chave in ("{{DIR_SRC}}", "{{DIR_TESTS}}") if chave in variables
    }
    if not caminhos_a_remover:
        return
    with open(dominios_path, "r", encoding="utf-8", newline="") as f:
        conteudo = f.read()
    novo_conteudo = _remover_entradas_dominios(conteudo, caminhos_a_remover)
    if novo_conteudo != conteudo:
        with open(dominios_path, "w", encoding="utf-8", newline="") as f:
            f.write(novo_conteudo)


def main():
    parser = argparse.ArgumentParser(description="Instancia uma squad agentica a partir do template com variaveis.")
    parser.add_argument("--config", required=True, help="Caminho para o JSON com as variaveis Handlebars.")
    parser.add_argument("--target", required=True, help="Caminho do diretorio onde o repositorio alvo sera gerado.")
    parser.add_argument(
        "--formato-cliente",
        default="claude",
        help="Lista separada por virgula dos formatos de cliente da Fabrica instaladora, claude e/ou copilot. Default claude, preserva o comportamento de hoje pra instalacao antiga sem marcador.",
    )
    args = parser.parse_args()

    config_path = os.path.abspath(args.config)
    target_dir = os.path.abspath(args.target)

    if not os.path.exists(config_path):
        print(f"Erro: Arquivo de configuracao {config_path} nao encontrado.", file=sys.stderr)
        sys.exit(1)

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            variables = json.load(f)
    except Exception as e:
        print(f"Erro ao ler JSON: {e}", file=sys.stderr)
        sys.exit(1)

    contract_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contract.json")
    try:
        with open(contract_path, "r", encoding="utf-8") as f:
            contract_data = json.load(f)
            required_vars = contract_data.get("required_vars", [])
    except Exception as e:
        print(f"Erro ao ler contract.json: {e}", file=sys.stderr)
        sys.exit(1)
    
    missing = [v for v in required_vars if v not in variables]
    if missing:
        print(f"Erro: O JSON de configuracao precisa conter todas as variaveis padrao. Faltam: {missing}", file=sys.stderr)
        sys.exit(1)

    # Limpeza e formatacao de variaveis
    for k, v in variables.items():
        if isinstance(v, str):
            # Converte backslash do windows para barra normal no JSON
            v = v.replace("\\", "/")
            # Garante que as variaveis DIR_ terminem com barra para nao criar src/src/tests/
            if k.startswith("{{DIR_") and not v.endswith("/"):
                v = v + "/"
            variables[k] = v

    # SPEC-038, Fluxo 1. Precisa estar disponivel antes do loop de
    # substituicao, pra resolver {{#if_hub}} de cada arquivo antes do
    # replace padrao de variaveis. {{TOPOLOGIA_REPOSITORIO}} esta em
    # required_vars de contract.json, o check de missing acima ja aborta
    # antes desta linha se a chave nao vier no config, entao o valor aqui
    # so pode ser "hub" ou "unico", nunca ausente de verdade. Qualquer
    # valor que nao seja "hub" cai no ramo else/vazio dos blocos
    # condicionais.
    eh_hub = variables.get("{{TOPOLOGIA_REPOSITORIO}}") == "hub"

    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    template_dir = os.path.abspath(os.path.join(scripts_dir, "..", "template"))

    if not os.path.exists(template_dir):
        print(f"Erro: Pasta template nao encontrada em {template_dir}.", file=sys.stderr)
        sys.exit(1)

    if not os.path.exists(target_dir):
        try:
            os.makedirs(target_dir)
        except OSError as e:
            print(f"Erro: Nao foi possivel criar o diretorio alvo {target_dir}, {e}", file=sys.stderr)
            sys.exit(1)

    norm_target = os.path.normcase(target_dir)
    norm_template = os.path.normcase(template_dir)
    if norm_target == norm_template or norm_template.startswith(norm_target + os.sep):
        # Protecao: Nao podemos varrer o target_dir se o template_dir estiver dentro dele!
        # Isso destruiria o proprio template.
        print("Erro de seguranca: O diretorio target nao pode conter a pasta template da propria ferramenta.", file=sys.stderr)
        sys.exit(1)

    print(f"Copiando de {template_dir} para {target_dir}...")
    
    arquivos_copiados = []
    erros_permissao = []

    def ignore_files(dir_path, contents):
        # Ignora lixo de python compilado e git
        return [c for c in contents if c == "__pycache__" or c.endswith(".pyc") or c == ".git"]
    
    # Copia customizada registrando o que foi tocado para o os.walk() restrito
    for src_root, dirs, files in os.walk(template_dir):
        ignored = ignore_files(src_root, dirs + files)
        dirs[:] = [d for d in dirs if d not in ignored]
        
        rel_dir = os.path.relpath(src_root, template_dir)
        target_root = os.path.join(target_dir, rel_dir)
        
        if not os.path.exists(target_root):
            os.makedirs(target_root)
            
        for file in files:
            if file in ignored:
                continue
            src_file = os.path.join(src_root, file)
            dst_file = os.path.normpath(os.path.join(target_root, file))
            # O alvo pode existir, copiamos por cima
            try:
                shutil.copy2(src_file, dst_file)
                arquivos_copiados.append(dst_file)
            except PermissionError:
                erros_permissao.append(dst_file)

    print("Substituindo variaveis...")
    count = 0

    for path in arquivos_copiados:
        if path.endswith((".pyc", ".png", ".jpg", ".exe", ".dll", ".zip")):
            continue
            
        try:
            # Preserva os LF originais usando newline=''
            with open(path, "r", encoding="utf-8", newline='') as f:
                original_content = f.read()
        except UnicodeDecodeError:
            continue
        except PermissionError:
            erros_permissao.append(path)
            continue

        # Pre-passada de validacao estrutural, ANTES de qualquer resolucao
        # de bloco ou substituicao de variavel. Ver _validar_marcadores_if_hub
        # pro achado real que motiva rodar isso separado da propria regex
        # de resolucao.
        try:
            _validar_marcadores_if_hub(original_content, os.path.relpath(path, target_dir))
        except ValueError as e:
            print(f"\nErro: bloco condicional malformado. {e}", file=sys.stderr)
            sys.exit(1)

        # Blocos condicionais resolvem ANTES do replace padrao de
        # variaveis, pra que o ramo escolhido ainda leve {{DIR_...}} cru
        # pro passo seguinte tratar normalmente.
        content = _resolver_condicionais_hub(original_content, eh_hub)

        new_content = content
        for old_var, new_val in variables.items():
            new_content = new_content.replace(old_var, new_val)

        if new_content != original_content or path.endswith(".jsonl"):
            if path.endswith(".jsonl"):
                # Regra de EOL: arquivos .jsonl sao sempre normalizados para LF puro,
                # independente do estilo do fonte, pois o ledger_validator rejeita CRLF.
                # Demais arquivos preservam o estilo de newline do arquivo original.
                new_content = new_content.replace('\r\n', '\n')
            # Escrita atomica com os.replace
            tmp_path = path + ".tmp"
            try:
                with open(tmp_path, "w", encoding="utf-8", newline='\n') as f:
                    f.write(new_content)
                os.replace(tmp_path, path)
                if new_content != original_content:
                    count += 1
            except PermissionError:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
                erros_permissao.append(path)

    if erros_permissao:
        print("\nAVISO: Os seguintes arquivos nao puderam ser alterados (PermissionError / Bloqueados):", file=sys.stderr)
        for e in erros_permissao:
            print(f" - {e}", file=sys.stderr)

    # SPEC-038, Fluxo 1. Hub nao tem codigo de producao proprio, ver
    # SPEC-032 e SPEC-034, entao nao ganha DIR_SRC nem DIR_TESTS. Squad de
    # topologia "unico" continua criando as duas pastas como sempre criou.
    # eh_hub ja foi calculado mais acima, antes do loop de substituicao.

    # Cria os diretorios customizados apontados no json (evita quebrar validadores)
    if not eh_hub:
        for chave in ["{{DIR_SRC}}", "{{DIR_TESTS}}"]:
            if chave in variables:
                dir_path = os.path.join(target_dir, variables[chave])
                os.makedirs(dir_path, exist_ok=True)
    else:
        _remover_dominios_de_src_e_tests(target_dir, variables)

    # Pos check: Procura por tokens orfaos Handlebars. Inclui os marcadores
    # de bloco condicional, {{#if_hub}}/{{else}}/{{/if_hub}}, que deveriam
    # ter sido totalmente resolvidos no loop acima, sobra aqui so indica
    # bloco malformado ou sem par no template fonte.
    regex_orfaos = re.compile(r"\{\{[A-Z_0-9]+\}\}|\{\{#if_hub\}\}|\{\{else\}\}|\{\{/if_hub\}\}")
    achados = 0
    arquivos_nao_verificados = []
    for path in arquivos_copiados:
        if not path.endswith((".pyc", ".png", ".exe", ".zip")):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    texto = f.read()
                    matches = regex_orfaos.findall(texto)
                    if matches:
                        print(f"AVISO: Tokens remanescentes encontrados em {path}: {set(matches)}", file=sys.stderr)
                        achados += len(matches)
            except (UnicodeDecodeError, PermissionError, OSError):
                # Arquivo binario, ilegivel ou bloqueado, nunca verificado de
                # verdade, registrado em vez de tratado como aprovado em
                # silencio, a falha de leitura nao prova ausencia de token.
                arquivos_nao_verificados.append(path)

    if arquivos_nao_verificados:
        print("\nAVISO: os arquivos abaixo nao puderam ser lidos na checagem de token orfao, confirme manualmente:", file=sys.stderr)
        for e in arquivos_nao_verificados:
            print(f" - {e}", file=sys.stderr)

    if achados > 0:
        print(f"\nERRO: {achados} ocorrencias de tokens orfaos encontradas. O template base ou o config JSON estao furados. Instanciacao abortada para proteger a integridade.", file=sys.stderr)
        sys.exit(1)

    # SPEC-056. Selecao dinamica do perfil de instrucoes do Copilot conforme
    # {{TIPO_PROJETO}}. Os dois arquivos fonte moram em .github/copilot-profiles/
    # dentro do proprio alvo, ja copiados e com variaveis substituidas pelo
    # loop acima. Roda depois da checagem de token orfao de proposito, pra
    # nao alterar arquivos_copiados nos dois loops anteriores. Escolhe um
    # perfil, grava como .github/copilot-instructions.md e remove a pasta de
    # perfis do alvo final, squad instanciada nunca carrega perfil solto.
    perfis_dir = os.path.join(target_dir, ".github", "copilot-profiles")
    if os.path.isdir(perfis_dir):
        tipo_projeto = variables.get("{{TIPO_PROJETO}}", "")
        nome_perfil = "java-microservices-agentic.md" if tipo_projeto == "java_backend" else "default.md"
        perfil_escolhido = os.path.join(perfis_dir, nome_perfil)
        if os.path.isfile(perfil_escolhido):
            destino_instrucoes = os.path.join(target_dir, ".github", "copilot-instructions.md")
            shutil.copy2(perfil_escolhido, destino_instrucoes)
            print(f"Perfil de Copilot {nome_perfil} selecionado, copiado para {destino_instrucoes}")
        else:
            print(f"AVISO: perfil de Copilot {nome_perfil} nao encontrado em {perfis_dir}.", file=sys.stderr)
        shutil.rmtree(perfis_dir)

    # SPEC-062. Materializacao condicional de .github/agents/*.agent.md
    # pros tres agentes isolados de produto que delegam via subagente
    # real, so quando 'copilot' esta entre os formatos pedidos. Roda
    # depois do bloco de perfil de Copilot acima, mesmo ponto de
    # pos-processamento condicional sobre o alvo final.
    _materializar_agentes_isolados_copilot(target_dir, args.formato_cliente)

    print(f"\nSucesso! Squad instanciada no alvo. {count} arquivos sofreram injecao dinamica de variaveis.")

if __name__ == "__main__":
    main()

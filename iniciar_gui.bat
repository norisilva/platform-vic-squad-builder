@echo off
setlocal EnableDelayedExpansion

:: SPEC-066, preparo de ambiente completo antes de abrir a GUI. Fluxo
:: linear, sem saida antecipada, as checagens de GitHub CLI e
:: GITHUB_TOKEN rodam sempre, mesmo quando o Python ja estava instalado.

:: ---------------------------------------------------------------
:: Cores ANSI truecolor, mesma paleta da marca em docs/assets/site.css
:: (--blueprint-2, --good, --pend). So cor aqui, sem chcp nem glifos
:: Unicode, pra nao arriscar mojibake num .bat que roda antes de
:: garantirmos que existe Python, onde acentuacao ja e delicada o
:: bastante. O truque de capturar o caractere ESC via "prompt" e o
:: jeito classico de fazer ANSI em batch puro.
:: ---------------------------------------------------------------
for /F "delims=#" %%E in ('"prompt #$E# & for %%E in (1) do rem"') do set "ESC=%%E"
set "VIC_RESET=%ESC%[0m"
set "VIC_BOLD=%ESC%[1m"
set "VIC_HEAD=%ESC%[38;2;27;58;92m"
set "VIC_OK=%ESC%[38;2;47;125;91m"
set "VIC_WARN=%ESC%[38;2;224;166;89m"

echo %VIC_HEAD%
echo                  ^|
echo                 /^|\
echo                / ^| \
echo               /__^|__\
echo       ~~~~~~~~~~~~~~~~~~~~
echo %VIC_BOLD%Vic Squad Builder%VIC_RESET%
echo.
echo %VIC_HEAD%%VIC_BOLD%Preparando o ambiente do Vic Squad Builder...%VIC_RESET%
echo.
echo Antes de abrir a interface visual, esta janela confere se o
echo computador ja tem tudo que a Fabrica precisa, Python, pip, as
echo dependencias do projeto, o GitHub CLI e a autenticacao do GitHub.
echo So instala ou ajeita o que realmente estiver faltando.
echo.

:: ---------------------------------------------------------------
:: 0. Diagnostico rapido, so leitura, nada e instalado aqui ainda.
::    Decide se da pra pular direto pra interface visual. As 5
::    checagens (Python, pip, dependencias, GitHub CLI, autenticacao)
::    moraram aqui duplicadas a mao, incluindo uma lista fixa de
::    "import yaml, pytest" que nao acompanhava template\requirements.txt
::    se ele mudasse, e divergiam da checagem que o card de ambiente da
::    propria GUI usa (checar_ambiente em instalar_gui.py). Agora so
::    localizamos um Python aqui, que e o unico passo que precisa
::    acontecer antes de existir um interpretador pra rodar qualquer
::    coisa, e delegamos as 5 checagens pra
::    "python instalar_gui.py --diagnostico", a mesma funcao que a GUI
::    usa, uma unica fonte de verdade.
:: ---------------------------------------------------------------
set "DIAG_PYTHON_EXE="
python --version >nul 2>&1
if not errorlevel 1 set "DIAG_PYTHON_EXE=python"
if not defined DIAG_PYTHON_EXE (
    if exist "%LocalAppData%\Programs\Python\Python311\python.exe" set "DIAG_PYTHON_EXE=%LocalAppData%\Programs\Python\Python311\python.exe"
)

set "TUDO_PRONTO="
if defined DIAG_PYTHON_EXE (
    "!DIAG_PYTHON_EXE!" instalar_gui.py --diagnostico
    if not errorlevel 1 set "TUDO_PRONTO=1"
) else (
    echo Isso e o que encontrei agora neste computador,
    echo   %VIC_WARN%FALTA Python%VIC_RESET%
    echo Sem o Python nao da pra checar pip, dependencias do projeto,
    echo GitHub CLI nem autenticacao ainda, essas checagens dependem dele.
)
echo.

if defined TUDO_PRONTO (
    echo %VIC_OK%%VIC_BOLD%Rota livre, tudo ja esta pronto neste computador.%VIC_RESET%
    echo Abrindo a interface visual direto, sem precisar instalar nada de novo.
    set "PYTHON_EXE=!DIAG_PYTHON_EXE!"
    goto :lancar_gui
)

echo So vou cuidar do que estiver marcado FALTA acima. Isso e coisa de
echo uma vez so, da proxima vez que voce abrir este arquivo a Fabrica
echo vai reconhecer que ja esta tudo pronto e pular direto pra
echo interface visual, sem passar por essas perguntas de novo.
echo.

:: ---------------------------------------------------------------
:: 1. Escopo de instalacao, usuario ou administrador
:: ---------------------------------------------------------------
set "INSTALL_SCOPE=user"
set "PIP_SCOPE_FLAG=--user"
echo %VIC_HEAD%%VIC_BOLD%Como deseja instalar as dependencias deste projeto?%VIC_RESET%
echo   1. Somente para o seu usuario, recomendado, nao exige administrador
echo   2. Para todo o sistema, exige rodar este arquivo como administrador
set "SCOPE_CHOICE="
set /p "SCOPE_CHOICE=Digite 1 ou 2, Enter mantem a opcao 1: "
if not defined SCOPE_CHOICE set "SCOPE_CHOICE=1"

if "%SCOPE_CHOICE%"=="2" (
    net session >nul 2>&1
    if errorlevel 1 (
        echo.
        echo A opcao 2 exige privilegios de administrador.
        echo Feche esta janela, clique com o botao direito em iniciar_gui.bat,
        echo escolha Executar como administrador e rode de novo escolhendo a opcao 2.
        echo Prosseguindo agora no modo de usuario.
        echo.
    ) else (
        set "INSTALL_SCOPE=admin"
        set "PIP_SCOPE_FLAG="
    )
)

:: ---------------------------------------------------------------
:: 2. Localiza o Python, baixa e instala se faltar
:: ---------------------------------------------------------------
set "PYTHON_EXE="
python --version >nul 2>&1
if not errorlevel 1 set "PYTHON_EXE=python"

if not defined PYTHON_EXE (
    set "LOCAL_PYTHON=%LocalAppData%\Programs\Python\Python311\python.exe"
    if exist "!LOCAL_PYTHON!" set "PYTHON_EXE=!LOCAL_PYTHON!"
)

if not defined PYTHON_EXE (
    echo.
    echo %VIC_WARN%[ATENCAO] Python nao foi encontrado no seu sistema.%VIC_RESET%
    echo Baixando o instalador do Python 3.11, isso pode levar alguns minutos...
    echo.
    powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe' -OutFile 'python_installer.exe'"

    if not exist "python_installer.exe" (
        echo Erro ao baixar o Python. Instale manualmente em python.org e rode este arquivo de novo.
        pause
        exit /b 1
    )

    echo Instalando o Python silenciosamente...
    if "%INSTALL_SCOPE%"=="admin" (
        echo Por favor, conceda permissao de administrador se o Windows solicitar.
        start /wait python_installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0
    ) else (
        rem InstallAllUsers=0 sozinho nao basta pra instalar sem admin.
        rem InstallLauncherAllUsers, a flag do Python Launcher (py.exe),
        rem vem 1 por padrao no instalador oficial, independente de
        rem InstallAllUsers, e sozinha ja exige elevacao. Sem zerar essa
        rem tambem, a opcao 1, "nao exige administrador", pedia UAC do
        rem mesmo jeito. Fonte, https://docs.python.org/3.11/using/windows.html
        echo Isso normalmente nao pede permissao de administrador. So pede,
        echo raramente, se o Windows precisar atualizar o C Runtime Library
        echo do sistema, algo fora do nosso controle, conceda se aparecer.
        start /wait python_installer.exe /quiet InstallAllUsers=0 InstallLauncherAllUsers=0 PrependPath=1 Include_test=0
    )
    del python_installer.exe

    set "LOCAL_PYTHON=%LocalAppData%\Programs\Python\Python311\python.exe"
    if exist "!LOCAL_PYTHON!" set "PYTHON_EXE=!LOCAL_PYTHON!"
    python --version >nul 2>&1
    if not errorlevel 1 set "PYTHON_EXE=python"

    if not defined PYTHON_EXE (
        echo.
        echo %VIC_WARN%O Python foi instalado, porem nao localizamos o executavel no caminho padrao.%VIC_RESET%
        echo Feche esta janela e execute iniciar_gui.bat novamente.
        pause
        exit /b 1
    )
    echo %VIC_OK%Python instalado com sucesso.%VIC_RESET%
)

echo Usando Python em, %PYTHON_EXE%

:: ---------------------------------------------------------------
:: 3. Checa e ajeita o pip
:: ---------------------------------------------------------------
"%PYTHON_EXE%" -m pip --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo %VIC_WARN%[ATENCAO] pip nao foi encontrado, tentando preparar via ensurepip...%VIC_RESET%
    "%PYTHON_EXE%" -m ensurepip --upgrade >nul 2>&1
    "%PYTHON_EXE%" -m pip --version >nul 2>&1
    if errorlevel 1 (
        echo %VIC_WARN%Nao foi possivel preparar o pip automaticamente.%VIC_RESET%
        echo Isso pode fazer falta mais tarde, veja https://pip.pypa.io/en/stable/installation
        echo Prosseguindo mesmo assim.
    ) else (
        echo %VIC_OK%pip preparado com sucesso.%VIC_RESET%
    )
)

:: ---------------------------------------------------------------
:: 4. Ajeita o PATH da pasta Scripts do usuario, onde ferramentas
::    instaladas via pip --user ficam
:: ---------------------------------------------------------------
if "%INSTALL_SCOPE%"=="user" (
    set "PATH_FIX_TMP=%TEMP%\vic_user_scripts.txt"
    "%PYTHON_EXE%" -c "import sysconfig; print(sysconfig.get_path('scripts', 'nt_user'))" > "!PATH_FIX_TMP!" 2>nul
    set "USER_SCRIPTS="
    if exist "!PATH_FIX_TMP!" set /p "USER_SCRIPTS=" < "!PATH_FIX_TMP!"
    del "!PATH_FIX_TMP!" >nul 2>&1
    if defined USER_SCRIPTS (
        powershell -NoProfile -Command "$t=$env:USER_SCRIPTS; $u=[Environment]::GetEnvironmentVariable('Path','User'); if (-not $u) { $u='' }; if ($u -notlike ('*' + $t + '*')) { [Environment]::SetEnvironmentVariable('Path', ($u.TrimEnd(';') + ';' + $t), 'User'); Write-Host 'PATH do usuario atualizado, abra um novo terminal para valer em outras janelas.' } else { Write-Host 'PATH do usuario ja inclui a pasta de scripts do Python.' }"
        set "PATH=%PATH%;%USER_SCRIPTS%"
    )
)

:: ---------------------------------------------------------------
:: 5. Instala as dependencias Python que o usuario normal precisa pra
::    USAR a squad instanciada, template\requirements.txt. O harness
::    de avaliacao, evals\requirements.txt, e coisa de quem desenvolve
::    a propria Fabrica, oferecido a parte na secao 9, opcional.
:: ---------------------------------------------------------------
if exist "template\requirements.txt" (
    echo.
    echo %VIC_HEAD%Instalando dependencias Python do projeto...%VIC_RESET%
    call :instalar_requirements_com_fallback_ssl "template\requirements.txt" "as dependencias do projeto"
) else (
    echo %VIC_WARN%[ATENCAO] template\requirements.txt nao encontrado, pulando instalacao de dependencias.%VIC_RESET%
)

:: ---------------------------------------------------------------
:: 6. Checa o GitHub CLI, instala se faltar. Roda sempre, mesmo se o
::    Python ja estava instalado de antemao. Tenta winget primeiro,
::    se faltar ou falhar baixa o zip oficial direto do GitHub,
::    versao fixa v2.98.0, e extrai em %USERPROFILE%\github\bin.
:: ---------------------------------------------------------------
echo.
where gh >nul 2>&1
if errorlevel 1 (
    echo %VIC_WARN%[ATENCAO] GitHub CLI, gh, nao foi encontrado no seu sistema.%VIC_RESET%
    echo A Fabrica usa o GitHub CLI para sincronizar issues e cards com o GitHub.
    set "GH_OK="
    where winget >nul 2>&1
    if not errorlevel 1 (
        echo Instalando GitHub CLI via winget...
        if "%INSTALL_SCOPE%"=="admin" (
            winget install --id GitHub.cli -e --silent --accept-source-agreements --accept-package-agreements --scope machine
        ) else (
            winget install --id GitHub.cli -e --silent --accept-source-agreements --accept-package-agreements --scope user
        )
        if not errorlevel 1 (
            set "GH_OK=1"
            echo %VIC_OK%GitHub CLI instalado.%VIC_RESET% Pode ser necessario abrir um novo terminal para o comando gh ficar disponivel no PATH.
        )
    )

    if not defined GH_OK (
        echo winget nao instalou o GitHub CLI, baixando o pacote oficial direto do GitHub...
        set "GH_ZIP=%TEMP%\gh_cli_download.zip"
        set "GH_DIR=%USERPROFILE%\github"
        rem URL fixa em v2.98.0, decisao consciente do dono do produto,
        rem precisa bump manual aqui de tempos em tempos. Ver item do
        rem instalador virar painel de controle agentico em
        rem specifications/RADAR-IDEIAS-FUTURAS.md, um agente resolve
        rem essa versao sozinho contra a API de releases do GitHub em
        rem vez de link fixo neste .bat.
        powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://github.com/cli/cli/releases/download/v2.98.0/gh_2.98.0_windows_amd64.zip' -OutFile '!GH_ZIP!'"

        if exist "!GH_ZIP!" (
            if not exist "!GH_DIR!" mkdir "!GH_DIR!"
            powershell -Command "Expand-Archive -Path '!GH_ZIP!' -DestinationPath '!GH_DIR!' -Force"
            del "!GH_ZIP!" >nul 2>&1

            if exist "!GH_DIR!\bin\gh.exe" (
                powershell -NoProfile -Command "$t='!GH_DIR!\bin'; $u=[Environment]::GetEnvironmentVariable('Path','User'); if (-not $u) { $u='' }; if ($u -notlike ('*' + $t + '*')) { [Environment]::SetEnvironmentVariable('Path', ($u.TrimEnd(';') + ';' + $t), 'User') }"
                set "PATH=%PATH%;!GH_DIR!\bin"
                set "GH_OK=1"
                echo %VIC_OK%GitHub CLI baixado e extraido%VIC_RESET% em !GH_DIR!\bin, PATH atualizado, abra um novo terminal para outros programas enxergarem o comando gh.
            ) else (
                echo %VIC_WARN%Baixei o pacote mas nao encontrei gh.exe depois de extrair.%VIC_RESET%
                echo Instale manualmente em https://cli.github.com e garanta que o comando gh fique disponivel no PATH.
            )
        ) else (
            echo %VIC_WARN%Nao consegui baixar o GitHub CLI.%VIC_RESET%
            echo Instale manualmente em https://cli.github.com e garanta que o comando gh fique disponivel no PATH.
        )
    )
) else (
    echo %VIC_OK%GitHub CLI encontrado.%VIC_RESET%
)

:: ---------------------------------------------------------------
:: 6.5. Recarrega o PATH desta sessao a partir do que winget acabou de
::      persistir no registro. O winget install acima atualiza o PATH
::      salvo (Machine ou User, conforme o escopo), mas NAO o PATH em
::      memoria deste cmd.exe que ja esta aberto, so um processo novo
::      herdaria o valor atualizado. Sem isso, o "where gh" logo
::      abaixo, e o proprio instalar_gui.py lancado no final deste
::      arquivo, no MESMO terminal, enxergam o PATH de antes do
::      winget rodar, sem o gh recem-instalado, mesmo com o executavel
::      ja existindo em disco. E exatamente o bug visto na pratica,
::      primeira abertura apos o winget instalar reporta gh ausente,
::      segunda abertura, terminal novo, ja funciona. O fallback via
::      zip mais acima ja se auto-corrige com "set PATH=...", winget
::      nao, entao recarregamos aqui pros dois casos por igual.
:: ---------------------------------------------------------------
set "PATH_ATUALIZADO="
for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')"`) do set "PATH_ATUALIZADO=%%P"
if defined PATH_ATUALIZADO set "PATH=%PATH%;%PATH_ATUALIZADO%"

:: ---------------------------------------------------------------
:: 7. Confere autenticacao real do GitHub, gh auth status, cobre quem
::    guarda o token como GITHUB_PAT em vez de GITHUB_TOKEN, que e o
::    unico nome, junto de GH_TOKEN, que o gh reconhece sozinho. Roda
::    sempre, mesmo se o Python ja estava instalado de antemao.
:: ---------------------------------------------------------------
echo.
set "GH_AUTH_OK="
set "GH_USABLE="
where gh >nul 2>&1
if not errorlevel 1 set "GH_USABLE=1"

if defined GH_USABLE (
    gh auth status >nul 2>&1
    if not errorlevel 1 set "GH_AUTH_OK=1"
)

:: So tenta a ponte GITHUB_PAT -> GITHUB_TOKEN se a checagem acima ja
:: falhou e GITHUB_TOKEN ainda nao existe. Testado contra um GITHUB_PAT
:: invalido de verdade nesta maquina, setar a variavel sem checar antes
:: derruba um login valido que ja existia no keyring do gh, a env var
:: tem prioridade sobre a sessao logada. Desfaz a ponte se nao ajudar,
:: pra nao deixar a sessao pior do que estava pro resto do script.
set "USOU_PONTE_PAT="
if not defined GH_AUTH_OK if not defined GITHUB_TOKEN if defined GITHUB_PAT (
    set "GITHUB_TOKEN=%GITHUB_PAT%"
    set "USOU_PONTE_PAT=1"
    if defined GH_USABLE (
        gh auth status >nul 2>&1
        if not errorlevel 1 set "GH_AUTH_OK=1"
    )
    if not defined GH_AUTH_OK set "GITHUB_TOKEN="
)

if defined GH_AUTH_OK (
    if defined USOU_PONTE_PAT (
        echo Encontrei a variavel GITHUB_PAT, usar o mesmo valor como GITHUB_TOKEN
        echo confirmou autenticacao, so nesta sessao do terminal. O GitHub CLI so
        echo reconhece GH_TOKEN ou GITHUB_TOKEN automaticamente. Pra valer sempre,
        echo copie o mesmo valor de GITHUB_PAT e rode num terminal novo,
        echo   setx GITHUB_TOKEN "o mesmo valor de GITHUB_PAT"
    ) else (
        echo %VIC_OK%GitHub CLI ja esta autenticado, gh auth status confirmou.%VIC_RESET%
    )
) else (
    if defined GITHUB_TOKEN (
        echo %VIC_WARN%Variavel de ambiente GITHUB_TOKEN ja esta definida, mas o gh auth
        echo status ainda nao confirmou autenticacao.%VIC_RESET% Confira se o token nao
        echo expirou e se tem o escopo repo.
    ) else (
        if defined GITHUB_PAT (
            echo %VIC_WARN%Encontrei a variavel GITHUB_PAT, mas usar o mesmo valor como
            echo GITHUB_TOKEN nao confirmou autenticacao.%VIC_RESET% Confira se o token nao
            echo expirou e se tem o escopo repo.
            echo.
        )
        echo %VIC_HEAD%%VIC_BOLD%Configuracao do token do GitHub%VIC_RESET%
        echo A Fabrica precisa de um token para sincronizar issues e cards.
        echo   1. Acesse https://github.com/settings/tokens
        echo   2. Clique em Generate new token, escolha o tipo classic
        echo   3. Marque o escopo repo, isso cobre leitura e escrita em repositorios
        echo   4. Copie o token gerado, ele so aparece uma vez
        echo   5. Defina a variavel de ambiente GITHUB_TOKEN com o valor copiado
        echo.
        echo Para definir agora, rode num terminal novo, setx GITHUB_TOKEN "seu_token_aqui"
        echo Depois feche e abra outro terminal para o valor valer.
        echo Se preferir, o instalador visual que abre a seguir tambem tem um campo para salvar o token.
    )
)

:: ---------------------------------------------------------------
:: 8. Opcional, modo dev de IA. evals\requirements.txt e o harness de
::    avaliacao end-to-end de quem desenvolve ou testa a propria
::    Fabrica, testes de hardening real, nao e coisa de usuario
::    normal. Exige Claude Code instalado, claude_agent_sdk chama o
::    comando claude por baixo pra dirigir as sessoes.
:: ---------------------------------------------------------------
echo.
echo %VIC_HEAD%%VIC_BOLD%Modo dev de IA, opcional%VIC_RESET%
echo A Fabrica tambem tem um harness de avaliacao end-to-end pra quem for
echo desenvolver ou testar a propria squad agentica, testes de hardening
echo de verdade contra a Fabrica. Isso exige o Claude Code instalado,
echo a dependencia claude_agent_sdk chama o comando claude por baixo.
set "DEV_MODE_CHOICE="
set /p "DEV_MODE_CHOICE=Instalar os componentes de teste de hardening agora? s ou n, Enter mantem n: "
if /i "%DEV_MODE_CHOICE%"=="s" (
    where claude >nul 2>&1
    if errorlevel 1 (
        echo %VIC_WARN%[ATENCAO] Claude Code, comando claude, nao foi encontrado no PATH.%VIC_RESET%
        echo O harness de avaliacao nao funciona sem ele, instale em
        echo https://claude.com/claude-code antes de usar o modo dev de IA.
    )
    if exist "evals\requirements.txt" (
        echo Instalando dependencias do modo dev de IA...
        call :instalar_requirements_com_fallback_ssl "evals\requirements.txt" "os componentes do modo dev de IA"
    ) else (
        echo %VIC_WARN%[ATENCAO] evals\requirements.txt nao encontrado, pulando.%VIC_RESET%
    )
)

:: ---------------------------------------------------------------
:: 9. Lanca o instalador visual
:: ---------------------------------------------------------------
:lancar_gui
echo.
echo %VIC_OK%%VIC_BOLD%Porto seguro. Rota clara, tripulacao pronta.%VIC_RESET%
echo Iniciando o Squad Agentic Builder UI...
"%PYTHON_EXE%" instalar_gui.py

exit /b

:: ---------------------------------------------------------------
:: Sub-rotina, so alcancada via "call", nunca por fluxo normal, ja que
:: fica depois do "exit /b" acima. Instala um arquivo requirements.txt
:: e, se falhar por erro de certificado SSL, self-signed certificate
:: in certificate chain, tenta corrigir sozinha antes de desistir.
::
:: Esse erro especifico normalmente nao e culpa do Python nem da
:: Fabrica, e sim de algo nesta rede ou maquina interceptando trafego
:: HTTPS e trocando o certificado por um proprio, mais comum em
:: antivirus com "escaneamento de conexoes seguras"/HTTPS ligado,
:: Kaspersky, ESET, Avast, McAfee, Bitdefender e outros, ou proxy,
:: firewall corporativo ou VPN fazendo inspecao SSL/TLS. O Windows ja
:: costuma confiar nesse certificado, porque quem o injetou tambem o
:: registra no repositorio de certificados do Windows, mas o Python
:: usa uma lista de certificados propria, certifi, separada da do
:: Windows, entao pip nao confia nele sozinho. E por isso o download
:: do instalador do Python, feito via Invoke-WebRequest do PowerShell,
:: que usa o repositorio do Windows, funciona nesta mesma maquina onde
:: o pip falha.
::
:: A correcao, pip-system-certs, faz o Python passar a enxergar o
:: mesmo repositorio de certificados que o Windows ja usa, em vez de
:: so a lista propria. Nao desliga verificacao de certificado nenhuma,
:: so amplia de qual fonte o Python confia. Versao fixa 5.0, escolhida
:: de proposito em vez da mais nova, 5.3+, que passou a exigir
:: pip>=24.2, mais novo do que o pip 24.0 que o instalador oficial do
:: Python 3.11.9 baixado acima traz de fabrica, nao vale a pena
:: arriscar a correcao falhar por exigir um pip mais novo do que o
:: disponivel. A 5.0 depende so de truststore, puro Python, sem
:: dependencias proprias, entao os dois wheels sao baixados direto do
:: PyPI via PowerShell, que ja confia no certificado da rede, e
:: instalados 100% offline depois, sem precisar o pip resolver nada
:: pela rede. Mesma decisao consciente de pin manual que o download do
:: GitHub CLI ja usa mais acima neste arquivo, precisa bump manual de
:: tempos em tempos.
:: %1 = caminho do requirements.txt, %2 = descricao pro texto pro usuario
:: ---------------------------------------------------------------
:instalar_requirements_com_fallback_ssl
set "SUBREQ_ARQUIVO=%~1"
set "SUBREQ_DESCRICAO=%~2"
set "SUBREQ_LOG=%TEMP%\vic_pip_%RANDOM%.log"

"%PYTHON_EXE%" -m pip install %PIP_SCOPE_FLAG% -r "%SUBREQ_ARQUIVO%" > "%SUBREQ_LOG%" 2>&1
set "SUBREQ_RC=%ERRORLEVEL%"
type "%SUBREQ_LOG%"

if "%SUBREQ_RC%"=="0" (
    del "%SUBREQ_LOG%" >nul 2>&1
    exit /b 0
)

findstr /C:"CERTIFICATE_VERIFY_FAILED" "%SUBREQ_LOG%" >nul 2>&1
if errorlevel 1 (
    echo.
    echo %VIC_WARN%[ATENCAO] Falha ao instalar %SUBREQ_DESCRICAO%.%VIC_RESET%
    echo Alguns recursos da Fabrica podem fazer falta ate isso ser resolvido manualmente.
    echo Rode mais tarde, %PYTHON_EXE% -m pip install -r %SUBREQ_ARQUIVO%
    del "%SUBREQ_LOG%" >nul 2>&1
    exit /b 1
)

echo.
echo %VIC_WARN%Tempestade em alto-mar, o download falhou por erro de certificado SSL,
echo self-signed certificate in certificate chain.%VIC_RESET% Normalmente isso e
echo antivirus com escaneamento de conexoes HTTPS ligado, Kaspersky, ESET,
echo Avast, McAfee, Bitdefender e outros, ou proxy/firewall/VPN corporativo
echo interceptando o trafego. O Windows ja confia nesse certificado, o
echo Python que usa uma lista propria e separada. Tentando corrigir
echo automaticamente, instalando pip-system-certs, que faz o Python
echo confiar no mesmo repositorio de certificados que o Windows ja usa...
echo.

set "SUBREQ_TRUSTSTORE_WHL=%TEMP%\truststore-0.10.4-py3-none-any.whl"
set "SUBREQ_CERT_WHL=%TEMP%\pip_system_certs-5.0-py3-none-any.whl"
powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://files.pythonhosted.org/packages/19/97/56608b2249fe206a67cd573bc93cd9896e1efb9e98bce9c163bcdc704b88/truststore-0.10.4-py3-none-any.whl' -OutFile '%SUBREQ_TRUSTSTORE_WHL%'; Invoke-WebRequest -Uri 'https://files.pythonhosted.org/packages/65/63/a115bbc7fc773b25fc0411b63b95459132017e243ab267983e643eee0d0b/pip_system_certs-5.0-py3-none-any.whl' -OutFile '%SUBREQ_CERT_WHL%'"

if not exist "%SUBREQ_CERT_WHL%" goto :subreq_correcao_falhou
if not exist "%SUBREQ_TRUSTSTORE_WHL%" goto :subreq_correcao_falhou
goto :subreq_correcao_baixada

:subreq_correcao_falhou
echo %VIC_WARN%Nao consegui baixar a correcao automatica tambem, o mesmo bloqueio
echo provavelmente afeta downloads em geral nesta rede.%VIC_RESET%
echo Alguns recursos da Fabrica podem fazer falta ate isso ser resolvido
echo manualmente, considere desativar temporariamente o escaneamento
echo HTTPS do antivirus e tentar de novo.
echo Rode mais tarde, %PYTHON_EXE% -m pip install -r %SUBREQ_ARQUIVO%
del "%SUBREQ_LOG%" >nul 2>&1
del "%SUBREQ_TRUSTSTORE_WHL%" >nul 2>&1
del "%SUBREQ_CERT_WHL%" >nul 2>&1
exit /b 1

:subreq_correcao_baixada

"%PYTHON_EXE%" -m pip install %PIP_SCOPE_FLAG% "%SUBREQ_TRUSTSTORE_WHL%" "%SUBREQ_CERT_WHL%" >nul 2>&1
del "%SUBREQ_TRUSTSTORE_WHL%" >nul 2>&1
del "%SUBREQ_CERT_WHL%" >nul 2>&1

echo Tentando instalar %SUBREQ_DESCRICAO% de novo...
"%PYTHON_EXE%" -m pip install %PIP_SCOPE_FLAG% -r "%SUBREQ_ARQUIVO%"
set "SUBREQ_RC=%ERRORLEVEL%"
if "%SUBREQ_RC%"=="0" (
    echo %VIC_OK%%SUBREQ_DESCRICAO% instaladas com sucesso depois da correcao de certificado.%VIC_RESET%
    echo Isso deve continuar funcionando nas proximas vezes, sem precisar repetir esse passo.
) else (
    echo %VIC_WARN%[ATENCAO] Ainda nao consegui instalar %SUBREQ_DESCRICAO% mesmo depois
    echo da correcao de certificado.%VIC_RESET% Confira o antivirus ou a rede manualmente.
    echo Rode mais tarde, %PYTHON_EXE% -m pip install -r %SUBREQ_ARQUIVO%
)
del "%SUBREQ_LOG%" >nul 2>&1
exit /b %SUBREQ_RC%

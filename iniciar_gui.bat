@echo off
setlocal EnableDelayedExpansion

:: SPEC-066, preparo de ambiente completo antes de abrir a GUI. Fluxo
:: linear, sem saida antecipada, as checagens de GitHub CLI e
:: GITHUB_TOKEN rodam sempre, mesmo quando o Python ja estava instalado.

echo.
echo Preparando o ambiente do Vic Squad Builder...
echo.

:: ---------------------------------------------------------------
:: 1. Escopo de instalacao, usuario ou administrador
:: ---------------------------------------------------------------
set "INSTALL_SCOPE=user"
set "PIP_SCOPE_FLAG=--user"
echo Como deseja instalar as dependencias deste projeto?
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
    echo [ATENCAO] Python nao foi encontrado no seu sistema.
    echo Baixando o instalador do Python 3.11, isso pode levar alguns minutos...
    echo.
    powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe' -OutFile 'python_installer.exe'"

    if not exist "python_installer.exe" (
        echo Erro ao baixar o Python. Instale manualmente em python.org e rode este arquivo de novo.
        pause
        exit /b 1
    )

    echo Instalando o Python silenciosamente...
    echo Por favor, conceda permissao de administrador se o Windows solicitar.
    if "%INSTALL_SCOPE%"=="admin" (
        start /wait python_installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0
    ) else (
        start /wait python_installer.exe /quiet InstallAllUsers=0 PrependPath=1 Include_test=0
    )
    del python_installer.exe

    set "LOCAL_PYTHON=%LocalAppData%\Programs\Python\Python311\python.exe"
    if exist "!LOCAL_PYTHON!" set "PYTHON_EXE=!LOCAL_PYTHON!"
    python --version >nul 2>&1
    if not errorlevel 1 set "PYTHON_EXE=python"

    if not defined PYTHON_EXE (
        echo.
        echo O Python foi instalado, porem nao localizamos o executavel no caminho padrao.
        echo Feche esta janela e execute iniciar_gui.bat novamente.
        pause
        exit /b 1
    )
    echo Python instalado com sucesso.
)

echo Usando Python em, %PYTHON_EXE%

:: ---------------------------------------------------------------
:: 3. Checa e ajeita o pip
:: ---------------------------------------------------------------
"%PYTHON_EXE%" -m pip --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ATENCAO] pip nao foi encontrado, tentando preparar via ensurepip...
    "%PYTHON_EXE%" -m ensurepip --upgrade >nul 2>&1
    "%PYTHON_EXE%" -m pip --version >nul 2>&1
    if errorlevel 1 (
        echo Nao foi possivel preparar o pip automaticamente.
        echo Isso pode fazer falta mais tarde, veja https://pip.pypa.io/en/stable/installation
        echo Prosseguindo mesmo assim.
    ) else (
        echo pip preparado com sucesso.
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
:: 5. Instala as dependencias Python do projeto. evals\requirements.txt
::    e a fonte unica, cobre os scripts da raiz e os de template\
:: ---------------------------------------------------------------
if exist "evals\requirements.txt" (
    echo.
    echo Instalando dependencias Python do projeto...
    "%PYTHON_EXE%" -m pip install %PIP_SCOPE_FLAG% -r evals\requirements.txt
    if errorlevel 1 (
        echo.
        echo [ATENCAO] Falha ao instalar uma ou mais dependencias Python.
        echo Alguns recursos da Fabrica podem fazer falta ate isso ser resolvido manualmente.
        echo Rode mais tarde, %PYTHON_EXE% -m pip install -r evals\requirements.txt
    )
) else (
    echo [ATENCAO] evals\requirements.txt nao encontrado, pulando instalacao de dependencias.
)

:: ---------------------------------------------------------------
:: 6. Checa o GitHub CLI, instala se faltar. Roda sempre, mesmo se o
::    Python ja estava instalado de antemao.
:: ---------------------------------------------------------------
echo.
where gh >nul 2>&1
if errorlevel 1 (
    echo [ATENCAO] GitHub CLI, gh, nao foi encontrado no seu sistema.
    echo A Fabrica usa o GitHub CLI para sincronizar issues e cards com o GitHub.
    where winget >nul 2>&1
    if errorlevel 1 (
        echo winget nao foi encontrado neste sistema, nao foi possivel instalar o GitHub CLI automaticamente.
        echo Instale manualmente em https://cli.github.com e garanta que o comando gh fique disponivel no PATH.
    ) else (
        echo Instalando GitHub CLI via winget...
        if "%INSTALL_SCOPE%"=="admin" (
            winget install --id GitHub.cli -e --silent --accept-source-agreements --accept-package-agreements --scope machine
        ) else (
            winget install --id GitHub.cli -e --silent --accept-source-agreements --accept-package-agreements --scope user
        )
        if errorlevel 1 (
            echo Nao foi possivel instalar o GitHub CLI automaticamente via winget.
            echo Instale manualmente em https://cli.github.com e garanta que o comando gh fique disponivel no PATH.
        ) else (
            echo GitHub CLI instalado. Pode ser necessario abrir um novo terminal para o comando gh ficar disponivel no PATH.
        )
    )
) else (
    echo GitHub CLI encontrado.
)

:: ---------------------------------------------------------------
:: 7. Orienta sobre o token classico do GitHub, escopo repo. Roda
::    sempre, mesmo se o Python ja estava instalado de antemao.
:: ---------------------------------------------------------------
echo.
if not defined GITHUB_TOKEN (
    echo Configuracao do token do GitHub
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
) else (
    echo Variavel de ambiente GITHUB_TOKEN ja esta definida.
)

:: ---------------------------------------------------------------
:: 8. Lanca o instalador visual
:: ---------------------------------------------------------------
echo.
echo Iniciando o Squad Agentic Builder UI...
"%PYTHON_EXE%" instalar_gui.py

exit /b

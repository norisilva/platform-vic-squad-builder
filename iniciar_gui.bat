@echo off
setlocal

:: Checa se o python ja esta no PATH
python --version >nul 2>&1
IF %ERRORLEVEL% EQU 0 (
    echo Iniciando o Squad Agentic Builder UI...
    python instalar_gui.py
    exit /b
)

:: Se nao estiver no PATH, tenta achar o Python em caminhos comuns de instalacao de usuario local
set "LOCAL_PYTHON=%LocalAppData%\Programs\Python\Python311\python.exe"
if exist "%LOCAL_PYTHON%" (
    echo Iniciando o Squad Agentic Builder UI...
    "%LOCAL_PYTHON%" instalar_gui.py
    exit /b
)

echo.
echo [ATENCAO] Python nao foi encontrado no seu sistema.
echo Para executar o Squad Agentic Builder UI, o Python e necessario.
echo Baixando o instalador do Python 3.11 (isso pode levar alguns minutos)...
echo.

powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe' -OutFile 'python_installer.exe'"

if not exist "python_installer.exe" (
    echo Erro ao baixar o Python. Por favor, instale manualmente de python.org
    pause
    exit /b
)

echo Instalando o Python silenciosamente...
echo Por favor, conceda permissao de administrador se o Windows solicitar.
start /wait python_installer.exe /quiet InstallAllUsers=0 PrependPath=1 Include_test=0

del python_installer.exe

echo.
echo Instalacao do Python concluida. Tentando iniciar o aplicativo...

:: Apos instalar silenciosamente, o Python devera estar no caminho local
if exist "%LOCAL_PYTHON%" (
    "%LOCAL_PYTHON%" instalar_gui.py
) else (
    echo.
    echo O Python foi instalado, porem nao localizamos o executavel no caminho padrao.
    echo Por favor, execute este arquivo novamente.
    pause
)

$ErrorActionPreference = 'Stop'

$SourceAgentDir = Join-Path $PSScriptRoot "agent"
$SourceSkillsDir = Join-Path $PSScriptRoot "skills"

$TargetAgentDir = "C:\Users\Windows 11\.claude\agents"
$TargetSkillsDir = "C:\Users\Windows 11\.claude\skills"

Write-Host "Instalando squad-consultor na camada pessoal..."

# Copiando agente
Copy-Item -Path "$SourceAgentDir\squad-consultor.agent.md" -Destination $TargetAgentDir -Force
Write-Host "Agente copiado para $TargetAgentDir."

# Copiando skills
$Skills = @("squad-setup", "squad-preselecao", "squad-validation", "squad-troubleshoot")
foreach ($Skill in $Skills) {
    $DestPath = Join-Path $TargetSkillsDir $Skill
    if (Test-Path $DestPath) {
        Remove-Item -Path $DestPath -Recurse -Force
    }
    Copy-Item -Path (Join-Path $SourceSkillsDir $Skill) -Destination $TargetSkillsDir -Recurse -Force
    Write-Host "Skill $Skill copiada para $TargetSkillsDir."
}

Write-Host "Instalacao concluida com sucesso!"

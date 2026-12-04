param([switch]$ComImagemChatGPT, [switch]$Desinstalar)
# Instala todas as skills da pasta skills\ no Claude, no Codex e no Antigravity (as pastas que existirem).
# Uso:  powershell -ExecutionPolicy Bypass -File .\install.ps1 [-ComImagemChatGPT] [-Desinstalar]
$ErrorActionPreference = 'Stop'
$origem = Join-Path $PSScriptRoot 'skills'
$skills = Get-ChildItem $origem -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') }
$destinos = @(
  @{ Nome = 'Claude';      Base = Join-Path $env:USERPROFILE '.claude' },
  @{ Nome = 'Codex';       Base = Join-Path $env:USERPROFILE '.codex' },
  @{ Nome = 'Antigravity'; Base = Join-Path $env:USERPROFILE '.gemini\antigravity' }
)
Write-Host "Skills da Volúpia: $($skills.Name -join ', ')`n"
$achou = 0
foreach ($d in $destinos) {
  if (-not (Test-Path $d.Base)) { Write-Host "-  $($d.Nome): não instalado neste computador, pulei"; continue }
  $achou++
  $pasta = Join-Path $d.Base 'skills'
  New-Item -ItemType Directory -Force $pasta | Out-Null
  foreach ($s in $skills) {
    $alvo = Join-Path $pasta $s.Name
    if (Test-Path $alvo) { Remove-Item -Recurse -Force $alvo }
    if ($Desinstalar) { Write-Host "x  $($d.Nome): $($s.Name) removida"; continue }
    Copy-Item -Recurse $s.FullName $alvo
    Write-Host "OK $($d.Nome): $($s.Name)"
  }
  if ($ComImagemChatGPT -and -not $Desinstalar) {
    $img = Join-Path $pasta 'gpt-image2-ratos'
    if (Test-Path $img) { Write-Host "OK $($d.Nome): gpt-image2-ratos (já estava)" }
    elseif (Get-Command git -ErrorAction SilentlyContinue) {
      git clone --depth 1 https://github.com/duduesh/gpt-image2-ratos $img 2>$null | Out-Null
      Write-Host "OK $($d.Nome): gpt-image2-ratos"
    } else { Write-Host "!  Sem git: baixe https://github.com/duduesh/gpt-image2-ratos e copie para $img" }
  }
}
if ($achou -eq 0) { Write-Host "`nNenhuma IA encontrada (Claude, Codex ou Antigravity). Instale uma e rode de novo." }
else { Write-Host "`nPronto. Feche e abra de novo a sua IA." }

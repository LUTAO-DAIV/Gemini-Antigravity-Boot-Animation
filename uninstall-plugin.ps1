# 一键卸载「Gemini 觉醒」MCP App 插件
$ErrorActionPreference = 'Stop'
$dest = Join-Path $env:USERPROFILE ".gemini\config\plugins\gemini-intro"
if (Test-Path $dest) {
  Remove-Item -Recurse -Force $dest
  Write-Host "✦ 已卸载插件：$dest"
  Write-Host "  重启或刷新 Antigravity 后生效。"
} else {
  Write-Host "未检测到已安装的插件目录：$dest"
}

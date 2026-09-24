# FRIDAY 2.0 - Windows Task Scheduler Setup Script
# Configures local autonomous background dispatch at 10:00 AM IST and 19:00 IST.
# Run in PowerShell as Administrator or regular user:

$RepoDir = "Q:\Friday 2.0-20260801T083249Z-1-001\Friday 2.0"
$PythonPath = (Get-Command python).Source

Write-Host "Registering FRIDAY 2.0 Scheduled Tasks in Windows Task Scheduler..." -ForegroundColor Cyan

# 1. Morning Brief at 10:00 AM IST
$MorningAction = New-ScheduledTaskAction -Execute $PythonPath -Argument "-c `"from friday.agents.orchestrator import AgentOrchestrator; AgentOrchestrator.run_morning_brief()`"" -WorkingDirectory $RepoDir
$MorningTrigger = New-ScheduledTaskTrigger -Daily -At "10:00 AM"
Register-ScheduledTask -TaskName "FRIDAY_Morning_Brief" -Action $MorningAction -Trigger $MorningTrigger -Description "FRIDAY 2.0 10:00 AM Morning Briefing" -Force

# 2. Evening Diff Brief at 19:00 IST (7:00 PM)
$EveningAction = New-ScheduledTaskAction -Execute $PythonPath -Argument "-c `"from friday.agents.orchestrator import AgentOrchestrator; AgentOrchestrator.run_evening_brief()`"" -WorkingDirectory $RepoDir
$EveningTrigger = New-ScheduledTaskTrigger -Daily -At "7:00 PM"
Register-ScheduledTask -TaskName "FRIDAY_Evening_Brief" -Action $EveningAction -Trigger $EveningTrigger -Description "FRIDAY 2.0 19:00 Evening Diff Briefing" -Force

Write-Host "[OK] FRIDAY 2.0 Scheduled Tasks registered successfully!" -ForegroundColor Green
Write-Host "Tasks: 'FRIDAY_Morning_Brief' (10:00 AM) and 'FRIDAY_Evening_Brief' (7:00 PM)" -ForegroundColor Green

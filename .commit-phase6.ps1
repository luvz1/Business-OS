git add Scripts/analytics_pipeline.py Agents/Analytics-Agent/agent.py Businesses/Digital-Products-Business/Publishing/Analytics-Collector/analytics_collector.py Businesses/Digital-Products-Business/Master-Orchestrator/orchestrator.py Systems/Execution-Engine/monitor.py Systems/Analytics-System/overview.md Systems/Analytics-System/infrastructure.md Systems/Analytics-System/metrics.md Systems/Analytics-System/workflows.md Systems/Analytics-System/automations.md Systems/Analytics-System/integrations.md Systems/Analytics-System/operations.md

if ($LASTEXITCODE -eq 0) {
    git commit -m "fix: Complete Phase 6 -- rewrite all 7 Systems/Analytics-System docs to match real pipeline"
    Write-Output "Commit successful!"
} else {
    Write-Output "git add failed"
}

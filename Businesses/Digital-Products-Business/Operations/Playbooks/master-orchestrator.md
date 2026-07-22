# Master Orchestrator — Department Playbook

> **Purpose:** Operating playbook for the Master Orchestrator department.
> **Owner:** CEO / Master Orchestrator
> **Version:** 1.0.0

## 1. Mission
Orchestrate all 14 departments through the 24-hour operating timetable. Ensure every department executes, every schedule runs, every failure is recovered, and the CEO is always informed.

## 2. Responsibilities
- Load and execute the 24-hour timetable via ScheduleEngine
- Dispatch departments at their scheduled times
- Monitor department health and trigger recovery
- Process events and escalate when needed
- Generate CEO briefings and health reports
- Track research IDs across all campaigns
- Manage the daily profit target mechanism
- Coordinate inter-department communication sync at 05:30

## 3. Inputs
- Events from all departments and external systems
- 24-hour timetable (`Operations/timetable.json`)
- Manual commands via CLI (`--department`, `--all`, `--recover`)
- Revenue data from Sales/Gumroad
- Health reports from all departments

## 4. Outputs
- Department dispatch commands
- Health reports and health score updates
- Timeline entries (every action logged)
- CEO Daily Briefings and evening summaries
- Recovery commands for failing departments
- Communication sync messages at 05:30

## 5. Internal Workflows
1. **run_cycle()** → process_events → calc_priorities → concurrent_dispatch → recalculate_health → finalize
2. **ScheduleEngine** → load_timetable → departments_for_hour → next_scheduled_department
3. **HealthEngine** → calculate_department_health → calculate_overall_health → update_state
4. **RecoveryEngine** → detect_failure → select_strategy → execute_recovery → log_outcome

## 6. External Workflows
- Receives events from all departments
- Sends dispatch commands to each department
- Reports to CEO Intelligence for briefing generation
- Syncs with Continuous Learning for improvement recommendations

## 7. KPIs
- Uptime percentage (target: 100%)
- Department dispatch success rate (target: >95%)
- Recovery success rate (target: >90%)
- CEO briefing delivery (target: 06:00 daily)
- Health score (target: >80)

## 8. Agents
- orchestrator.py (main engine)
- ScheduleEngine (timetable dispatch)
- HealthEngine (health monitoring)
- RecoveryEngine (failure recovery)
- EventEngine (event processing)
- Timeline (action logging)

## 9. Skills
- Department dispatch
- Health monitoring
- Recovery execution
- Event processing
- Report generation
- Timeline management

## 10. Tools
- ThreadPoolExecutor (concurrent dispatch)
- JSON file system (state persistence)
- CLI argument parser (manual commands)
- Subprocess (department execution)

## 11. Memory
- `Master-Orchestrator/state.json` — current company state
- `Master-Orchestrator/health.json` — health score history
- `Master-Orchestrator/departments.json` — department registry
- `Master-Orchestrator/timeline.json` — action log

## 12. Learning
- Track dispatch failures → improve retry strategies
- Monitor execution times → optimize scheduling
- Analyze recovery patterns → refine recovery strategies
- Report findings to Continuous Learning

## 13. Reports
- CEO Daily Briefing (06:00 mandatory)
- CEO Evening Briefing (23:00)
- Health reports (per-cycle)
- Recovery reports (per-failure)

## 14. Automation Rules
- Run `run_cycle()` at every timetable hour
- Auto-recover failed departments up to 3 retries
- Escalate persistent failures to CEO alert
- Never run departments outside their scheduled window (exception: catchup mode)

## 15. Escalation Rules
- 1st failure → auto-retry
- 2nd failure → alternate recovery strategy
- 3rd failure → mark department FAILED, notify CEO
- Critical system failure → immediate Recovery Engine intervention

## 16. Recovery Rules
- API failures → retry with backoff (5s, 15s, 30s)
- Department script errors → retry department
- State corruption → restore from last known good state
- Health score collapse → trigger Recovery Engine

## 17. Success Criteria
- All 14 departments execute daily
- 06:00 CEO Briefing generates every day without fail
- Health score stays above 80
- Failed departments recover within 3 retries
- Timeline records every action
- No department runs without orchestrator dispatch

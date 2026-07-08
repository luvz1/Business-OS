# Experiment Department — Workflows

> **Purpose:** Standard operating workflows for experiment design, execution, and analysis.
> **Owner:** Experiment Department

---

## Workflow 1: Experiment Proposal & Authorization (On Demand)

```
Trigger: Department proposes an experiment idea
Inputs:
  ├── Hypothesis (what we want to test)
  ├── Success criteria (what "win" looks like)
  ├── Resources needed (time, tools, content)
  └── Risk assessment

Process:
  1. Refine hypothesis into "If [change] then [outcome] because [reason]" format
  2. Design experiment: variable, control, duration, sample size
  3. Define success criteria (minimum 2 metrics: primary + secondary)
  4. Set significance threshold (default: 95% confidence)
  5. Estimate resource requirements
  6. Package into experiment proposal (schema)
  7. Route to Executive Decision for authorization
  8. If authorized → add to experiment queue
  9. If rejected → document rejection reason

Output: experiment-proposal.json → Executive Decision Department
```

## Workflow 2: Run Experiment (From Queue)

```
Trigger: Experiment is next in queue and resources are available
Inputs:
  ├── Approved experiment proposal
  ├── Required resources (product, content, design)
  └── Baseline metrics

Process:
  1. Notify relevant departments of experiment start
  2. Set up experiment conditions (control + variant)
  3. Run experiment for specified duration
  4. Monitor for anomalies during run (stop early if issues)
  5. At end of duration:
     a. Collect results data
     b. Run statistical significance test
     c. Compare results vs success criteria
  6. Determine outcome: PASS / FAIL / INCONCLUSIVE
  7. Create experiment results report
  8. Make go/no-go recommendation
  9. Route to Executive Decision for action

Output: experiment-results.json → Requesting department + Executive Decision
```

## Workflow 3: Experiment Analysis & Learning Capture (Post-Experiment)

```
Trigger: Experiment results are in and decision is made
Inputs:
  ├── Experiment results
  ├── Decision (go/no-go)
  └── Implementation plan (if go)

Process:
  1. Analyze: why did it work / not work?
  2. Document key learnings (what we now know that we didn't before)
  3. Add learnings to Knowledge-Base for future reference
  4. If GO → track implementation and follow-up results
  5. If NO-GO → document what would need to change to revisit
  6. Archive experiment record
  7. Propose next experiment (iteration or new direction)

Output: Learning summary → Knowledge-Base + memory.md
```

## Workflow 4: Experiment Idea Generation (Monthly)

```
Trigger: Monthly (first week)
Inputs:
  ├── Department performance data
  ├── Current experiment queue status
  └── Strategic priorities

Process:
  1. Review performance data from all departments
  2. Identify areas with highest uncertainty / biggest potential impact
  3. Brainstorm testable hypotheses for each area
  4. Prioritize by: potential impact × ease of testing
  5. Add top ideas to experiment queue
  6. Present queue to Executive Decision for prioritization

Output: Experiment queue update → Executive Decision Department
```

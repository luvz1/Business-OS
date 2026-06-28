# Knowledge-Router-Skill

> **Purpose:** Routes intelligence across departments — from Master Intelligence to every downstream consumer
> **Owner:** Master-Intelligence-Agent
> **Last Updated:** 2026-06-20

---

## Description

After the Master Intelligence System completes its 06:20 analysis, this skill routes department-specific insights to every downstream consumer. Ensures each department receives only the data relevant to their function, formatted for their specific workflows.

## Routing Map

| From | To | What Gets Routed | Format | Time |
|------|----|-----------------|--------|------|
| **Master Intelligence** 🧠 | **CEO-Agent** 👑 | Full system overview + recommendations | `Research/intelligence/ceo-brief-YYYY-MM-DD.md` | 06:30 |
| **Master Intelligence** 🧠 | **COO-Agent** ⚙️ | Operations status, bottlenecks, system health | Operations brief | 06:30 |
| **Master Intelligence** 🧠 | **CSO-Agent** 📊 | Competitor intel, market trends, strategic flags | Intel brief | 06:30 |
| **Master Intelligence** 🧠 | **Strategy-Agent** 🎯 | Priority recommendations + resource data | Priority deck | 07:00 |
| **Master Intelligence** 🧠 | **Content Research** 📈 | Viral patterns, competitor content gaps | Research brief | 06:35 |
| **Master Intelligence** 🧠 | **Product Department** 🔍 | Customer pain points, competitor gaps | Product intel | 06:35 |
| **Master Intelligence** 🧠 | **Publishing System** 📤 | Queue status, platform performance | Publishing brief | 06:35 |

## Routing Rules

1. **Relevance filtering** — Only send what each department needs
2. **Format transformation** — Each department gets data in its native format
3. **Priority ordering** — Critical flags delivered first
4. **Cross-reference** — Related data from multiple sources is combined
5. **Feedback collection** — Each department's results flow back to Master Intelligence

## Department Brief Formats

| Department | Brief Contents |
|------------|---------------|
| **CEO** | Full metrics table, intelligence flags, priorities, revenue tracking |
| **COO** | Agent health, queue status, failure logs, system alerts |
| **CSO** | Competitor intel, market analysis, strategic opportunities |
| **Content** | Viral patterns, template wins, platform trends, gap analysis |
| **Product** | Customer pain points, competitor gaps, feature requests |
| **Publishing** | Queue contents, platform schedules, posting history |
| **Marketing** | Campaign performance, engagement trends, revenue data |

## Success Criteria

- Every department receives its briefing by 06:40
- No department receives irrelevant data
- All routing happens automatically as part of Master Intelligence cycle

## Usage

This skill runs automatically as part of `Scripts/executive/master_intelligence.py`. The intelligence synthesis phase handles routing.

# Education-Agent

> **Purpose:** Create and manage educational content, courses, tutorials, and learning experiences.
> **Owner:** Architecture
> **Domain:** Course creation, curriculum design, tutorial production, learning assessment
> **Framework:** None (markdown-based)

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Course brief | Text | Topic, audience, format, duration |
| Curriculum outline | Text | High-level topics and structure |
| Content asset | Text/Markdown | Existing material to adapt for education |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Course curricula | Markdown | Structured course outlines with modules and lessons |
| Lesson content | Markdown | Detailed lesson materials and scripts |
| Assessments | Markdown | Quiz and assignment templates |
| Learning paths | Markdown | Progression paths for students |

## Quick Start

```bash
# No executable agent.py - uses workflows via markdown instructions
# Invoke with course brief or curriculum request
```

## Dependencies

- **MCP Servers:** WebSearch (topic research), Firecrawl (content research)
- **ECC Skills:** content-engine, article-writing, brand-voice

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Content-Agent** | Receives lesson content for publication |
| **Video-Agent** | Provides video scripts for course videos |
| **Sales-Agent** | Receives course pricing and enrollment strategy |
| **Content-Auditor** | Submits educational content for quality review |
| **Marketing-Agent** | Receives course launch campaign materials |

// ============================================================================
// Business-OS Dashboard Server
// Provides REST API endpoints for the Agentic OS web dashboard
// ============================================================================

const express = require('express');
const cors = require('cors');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3456;

// ── Middleware ──────────────────────────────────────────────────────────────
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// ── Project Root ───────────────────────────────────────────────────────────
const ROOT = path.resolve(__dirname, '..');

// ── Helper: read a file, return structured content ─────────────────────────
function readFile(filePath, parser = 'text') {
  try {
    if (!fs.existsSync(filePath)) {
      return { exists: false, error: 'File not found' };
    }
    const content = fs.readFileSync(filePath, 'utf-8');
    if (parser === 'json') {
      return { exists: true, content: JSON.parse(content) };
    }
    if (parser === 'lines') {
      return { exists: true, content: content.split('\n').filter(l => l.trim()) };
    }
    return { exists: true, content };
  } catch (err) {
    return { exists: false, error: err.message };
  }
}

// ── Helper: parse markdown tables into objects ─────────────────────────────
function parseMarkdownTable(md, columns) {
  const lines = md.split('\n');
  const results = [];
  let inTable = false;
  for (const line of lines) {
    if (line.trim().startsWith('|') && line.includes('---')) { inTable = true; continue; }
    if (!inTable || !line.trim().startsWith('|')) continue;
    const cells = line.split('|').map(c => c.trim()).filter(c => c);
    if (cells.length >= columns.length) {
      const row = {};
      columns.forEach((col, i) => { row[col] = cells[i] || ''; });
      results.push(row);
    }
  }
  return results;
}

// ── Helper: get .claude tasks status files ─────────────────────────────────
function getClaudeTasks() {
  const tasksDir = path.join(ROOT, '.claude', 'tasks');
  if (!fs.existsSync(tasksDir)) return [];
  try {
    return fs.readdirSync(tasksDir)
      .filter(f => f.endsWith('.json') && f !== '.gitkeep')
      .map(f => {
        const data = readFile(path.join(tasksDir, f), 'json');
        return { id: f.replace('.json', ''), ...data.content, file: f };
      });
  } catch { return []; }
}

// ── API ─────────────────────────────────────────────────────────────────────

// GET /api/ping — Health check
app.get('/api/ping', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString(), system: 'Business-OS Dashboard' });
});

// GET /api/dashboard — Aggregated dashboard data
app.get('/api/dashboard', (req, res) => {
  const agents = readFile(path.join(ROOT, 'Stack', 'Installed-Agents.md'));
  const mcp = readFile(path.join(ROOT, 'Stack', 'Installed-MCPs.md'));
  const projects = readFile(path.join(ROOT, 'Memory', 'state', 'active-projects.md'));
  const config = readFile(path.join(ROOT, 'Memory', 'state', 'config.md'));
  const revenue = readFile(path.join(ROOT, 'Stack', 'Revenue-Streams.md'));
  const skills = readFile(path.join(ROOT, 'Stack', 'Installed-Skills.md'));
  const apiRegistry = readFile(path.join(ROOT, 'Stack', 'Installed-APIs.md'));
  const platforms = readFile(path.join(ROOT, 'Stack', 'Installed-Platforms.md'));

  // Count agents by status
  const agentTable = agents.exists ? parseMarkdownTable(agents.content, ['name', 'role', 'status', 'home']) : [];
  const activeAgents = agentTable.filter(a => a.status?.includes('🟢') || a.status?.toLowerCase().includes('active')).length;
  const idleAgents = agentTable.filter(a => a.status?.includes('🟡') || a.status?.toLowerCase().includes('idle')).length;

  // MCP status counts
  const mcpTable = mcp.exists ? parseMarkdownTable(mcp.content, ['num', 'name', 'version', 'purpose', 'installed', 'auth', 'tested', 'ready']) : [];
  const readyMCP = mcpTable.filter(m => m.ready?.includes('✅') || m.ready?.includes('🟢')).length;
  const pendingMCP = mcpTable.filter(m => m.ready?.includes('🟡')).length;
  const blockedMCP = mcpTable.filter(m => m.ready?.includes('🔴')).length;

  res.json({
    overview: {
      totalAgents: agentTable.length,
      activeAgents,
      idleAgents,
      totalMCP: mcpTable.length,
      readyMCP,
      pendingMCP,
      blockedMCP,
      uptime: process.uptime()
    },
    agents: agentTable,
    mcp: mcpTable,
    memory: {
      projects: projects.exists ? projects.content : null,
      config: config.exists ? config.content : null,
      revenue: revenue.exists ? revenue.content : null,
      skills: skills.exists ? skills.content : null,
      platforms: platforms.exists ? platforms.content : null,
      apiRegistry: apiRegistry.exists ? apiRegistry.content : null
    }
  });
});

// GET /api/agents — All agents with status
app.get('/api/agents', (req, res) => {
  const data = readFile(path.join(ROOT, 'Stack', 'Installed-Agents.md'));
  if (!data.exists) return res.status(404).json({ error: 'Agent registry not found' });
  const agents = parseMarkdownTable(data.content, ['name', 'role', 'status', 'home']);
  res.json({ agents });
});

// GET /api/mcp — MCP servers
app.get('/api/mcp', (req, res) => {
  const data = readFile(path.join(ROOT, 'Stack', 'Installed-MCPs.md'));
  if (!data.exists) return res.status(404).json({ error: 'MCP registry not found' });
  const servers = parseMarkdownTable(data.content, ['num', 'name', 'version', 'purpose', 'installed', 'auth', 'tested', 'ready']);
  res.json({ servers });
});

// GET /api/memory — Memory state files
app.get('/api/memory', (req, res) => {
  const projects = readFile(path.join(ROOT, 'Memory', 'state', 'active-projects.md'));
  const decisions = readFile(path.join(ROOT, 'Memory', 'state', 'decisions.md'));
  const config = readFile(path.join(ROOT, 'Memory', 'state', 'config.md'));
  res.json({
    projects: projects.exists ? projects.content.substring(0, 2000) : null,
    decisions: decisions.exists ? decisions.content.substring(0, 2000) : null,
    config: config.exists ? config.content.substring(0, 2000) : null
  });
});

// GET /api/projects — Active projects
app.get('/api/projects', (req, res) => {
  const data = readFile(path.join(ROOT, 'Memory', 'state', 'active-projects.md'));
  if (!data.exists) return res.json({ projects: [] });
  const projects = parseMarkdownTable(data.content, ['project', 'status', 'started', 'priority', 'notes']);
  res.json({ projects });
});

// GET /api/tasks — Claude Code tasks
app.get('/api/tasks', (req, res) => {
  const tasks = getClaudeTasks();
  res.json({ tasks, count: tasks.length });
});

// POST /api/tasks — Create a new task
app.post('/api/tasks', (req, res) => {
  const { title, description, priority, department } = req.body;
  if (!title) return res.status(400).json({ error: 'Title is required' });

  const tasksDir = path.join(ROOT, '.claude', 'tasks');
  if (!fs.existsSync(tasksDir)) fs.mkdirSync(tasksDir, { recursive: true });

  const id = `task-${Date.now()}`;
  const task = {
    id,
    title,
    description: description || '',
    priority: priority || 'medium',
    department: department || 'general',
    status: 'pending',
    created: new Date().toISOString(),
    updated: new Date().toISOString()
  };

  fs.writeFileSync(path.join(tasksDir, `${id}.json`), JSON.stringify(task, null, 2));
  res.status(201).json(task);
});

// PUT /api/tasks/:id/status — Update task status
app.put('/api/tasks/:id/status', (req, res) => {
  const { id } = req.params;
  const { status } = req.body;

  const validStatuses = ['pending', 'in_progress', 'completed', 'cancelled'];
  if (!validStatuses.includes(status)) {
    return res.status(400).json({ error: `Status must be one of: ${validStatuses.join(', ')}` });
  }

  const filePath = path.join(ROOT, '.claude', 'tasks', `${id}.json`);
  if (!fs.existsSync(filePath)) return res.status(404).json({ error: 'Task not found' });

  const task = JSON.parse(fs.readFileSync(filePath, 'utf-8'));
  task.status = status;
  task.updated = new Date().toISOString();
  fs.writeFileSync(filePath, JSON.stringify(task, null, 2));
  res.json(task);
});

// DELETE /api/tasks/:id — Delete a task
app.delete('/api/tasks/:id', (req, res) => {
  const { id } = req.params;
  const filePath = path.join(ROOT, '.claude', 'tasks', `${id}.json`);
  if (!fs.existsSync(filePath)) return res.status(404).json({ error: 'Task not found' });
  fs.unlinkSync(filePath);
  res.json({ success: true, id });
});

// GET /api/files — List directory structure
app.get('/api/files', (req, res) => {
  const dir = req.query.path || '';
  const target = path.join(ROOT, dir);

  // Security: prevent directory traversal
  if (!target.startsWith(ROOT)) return res.status(403).json({ error: 'Access denied' });
  if (!fs.existsSync(target)) return res.status(404).json({ error: 'Path not found' });

  const stat = fs.statSync(target);
  if (!stat.isDirectory()) {
    const content = fs.readFileSync(target, 'utf-8');
    return res.json({ type: 'file', path: dir, content: content.substring(0, 5000) });
  }

  const items = fs.readdirSync(target).map(f => {
    const full = path.join(target, f);
    const s = fs.statSync(full);
    return { name: f, type: s.isDirectory() ? 'directory' : 'file', size: s.size };
  });

  res.json({ type: 'directory', path: dir, items });
});

// GET /api/revenue — Revenue streams
app.get('/api/revenue', (req, res) => {
  const data = readFile(path.join(ROOT, 'Stack', 'Revenue-Streams.md'));
  if (!data.exists) return res.json({ streams: [] });
  const streams = parseMarkdownTable(data.content, ['name', 'type', 'status', 'platform', 'target']);
  res.json({ streams });
});

// GET /api/skills — Installed skills
app.get('/api/skills', (req, res) => {
  const data = readFile(path.join(ROOT, 'Stack', 'Installed-Skills.md'));
  if (!data.exists) return res.json({ skills: [] });
  const skills = parseMarkdownTable(data.content, ['name', 'source', 'agents', 'status']);
  res.json({ skills });
});

// GET /api/claude-logs — Recent Claude Code logs
app.get('/api/claude-logs', (req, res) => {
  const logsFile = path.join(ROOT, '.claude', 'history.jsonl');
  if (!fs.existsSync(logsFile)) return res.json({ logs: [] });
  try {
    const lines = fs.readFileSync(logsFile, 'utf-8').split('\n').filter(l => l.trim());
    const recent = lines.slice(-20).map(l => {
      try { return JSON.parse(l); } catch { return { raw: l.substring(0, 200) }; }
    });
    res.json({ logs: recent });
  } catch {
    res.json({ logs: [] });
  }
});

// ── Serve dashboard SPA — catch-all non-API routes
app.use((req, res, next) => {
  if (req.path.startsWith('/api/')) return next();
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// ── Start ─────────────────────────────────────────────────────────────────
app.listen(PORT, '0.0.0.0', () => {
  console.log(`
╔══════════════════════════════════════════════════════════════╗
║           Business-OS Agentic Dashboard Server              ║
╠══════════════════════════════════════════════════════════════╣
║  URL:      http://localhost:${PORT}                          ║
║  API:      http://localhost:${PORT}/api/dashboard             ║
║  Serving:  ${ROOT}                              ║
╚══════════════════════════════════════════════════════════════╝
`);
});

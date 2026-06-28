// ============================================================================
// Business-OS Claude Code Observatory
// Real-time session observer — watches .claude/ for live events
// and streams them via WebSocket to the dashboard UI
// ============================================================================

const express = require('express');
const http = require('http');
const { WebSocketServer } = require('ws');
const fs = require('fs');
const path = require('path');
const chokidar = require('chokidar');

const PORT = process.env.PORT || 3457;

// ── File paths ──────────────────────────────────────────────────────────────
const CLAUDE_DIR = path.resolve(process.env.HOME || process.env.USERPROFILE, '.claude');
const HISTORY_FILE = path.join(CLAUDE_DIR, 'history.jsonl');
const SESSIONS_DIR = path.join(CLAUDE_DIR, 'sessions');
const FILE_HISTORY_DIR = path.join(CLAUDE_DIR, 'file-history');
const PROJECT_ROOT = path.resolve(__dirname, '..');
const AGENT_TRACKER_DIR = path.join(PROJECT_ROOT, 'Agent-Tracker');
const AGENT_CURRENT_FILE = path.join(AGENT_TRACKER_DIR, 'current.json');
const AGENT_HISTORY_FILE = path.join(AGENT_TRACKER_DIR, 'history.jsonl');

// ── WebSocket clients ─────────────────────────────────────────────────────
const wssClients = new Set();
function broadcast(type, data) {
  const msg = JSON.stringify({ type, data, timestamp: Date.now() });
  for (const ws of wssClients) {
    if (ws.readyState === 1) ws.send(msg);
  }
}

// ── History watcher (tailing) ──────────────────────────────────────────────
// We keep a position cursor so we only emit NEW lines
let historyPosition = 0;
try {
  if (fs.existsSync(HISTORY_FILE)) {
    historyPosition = fs.statSync(HISTORY_FILE).size;
  }
} catch (e) { /* ignore */ }

function readNewHistoryLines() {
  try {
    if (!fs.existsSync(HISTORY_FILE)) return [];
    const stats = fs.statSync(HISTORY_FILE);
    if (stats.size <= historyPosition) return [];

    const fd = fs.openSync(HISTORY_FILE, 'r');
    const buf = Buffer.alloc(stats.size - historyPosition);
    fs.readSync(fd, buf, 0, buf.length, historyPosition);
    fs.closeSync(fd);

    historyPosition = stats.size;
    const text = buf.toString('utf-8');
    return text.split('\n').filter(l => l.trim()).map(line => {
      try { return JSON.parse(line); } catch { return null; }
    }).filter(Boolean);
  } catch (e) {
    console.error('[history] read error:', e.message);
    return [];
  }
}

// ── Session status reader ──────────────────────────────────────────────────
function readAllSessions() {
  try {
    if (!fs.existsSync(SESSIONS_DIR)) return [];
    return fs.readdirSync(SESSIONS_DIR)
      .filter(f => f.endsWith('.json'))
      .map(f => {
        try {
          const data = JSON.parse(fs.readFileSync(path.join(SESSIONS_DIR, f), 'utf-8'));
          return { id: f.replace('.json', ''), ...data };
        } catch { return null; }
      })
      .filter(Boolean);
  } catch (e) {
    console.error('[sessions] read error:', e.message);
    return [];
  }
}

// ── File-history watcher ──────────────────────────────────────────────────
// Maps sessionId -> set of known file hashes
const knownFileOps = new Map();

function indexFileHistory() {
  try {
    if (!fs.existsSync(FILE_HISTORY_DIR)) return;
    const sessions = fs.readdirSync(FILE_HISTORY_DIR);
    for (const sessionId of sessions) {
      const sessionDir = path.join(FILE_HISTORY_DIR, sessionId);
      if (!fs.statSync(sessionDir).isDirectory()) continue;

      if (!knownFileOps.has(sessionId)) {
        knownFileOps.set(sessionId, new Set());
      }
      const known = knownFileOps.get(sessionId);

      const files = fs.readdirSync(sessionDir);
      for (const f of files) {
        if (!known.has(f)) {
          known.add(f);
          // Read the file content to see what was written
          try {
            const content = fs.readFileSync(path.join(sessionDir, f), 'utf-8');
            const lines = content.split('\n').length;
            const isCreate = f.endsWith('@v1');
            broadcast('FILE_OP', {
              sessionId,
              fileHash: f,
              version: f.includes('@v') ? f.split('@v')[1] : '?',
              isCreate,
              lines,
              preview: content.substring(0, 200),
              size: content.length
            });
          } catch { /* skip unreadable */ }
        }
      }
    }
  } catch (e) {
    console.error('[file-history] index error:', e.message);
  }
}

// ── Agent tracker helpers ──────────────────────────────────────────────────
function readCurrentAgent() {
  try {
    if (!fs.existsSync(AGENT_CURRENT_FILE)) return null;
    return JSON.parse(fs.readFileSync(AGENT_CURRENT_FILE, 'utf-8'));
  } catch { return null; }
}

function readAgentHistory(limit = 30) {
  try {
    if (!fs.existsSync(AGENT_HISTORY_FILE)) return [];
    const content = fs.readFileSync(AGENT_HISTORY_FILE, 'utf-8');
    const lines = content.split('\n').filter(l => l.trim()).slice(-limit);
    // Return chronologically (oldest first now, then reverse for display)
    return lines.map(l => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
  } catch { return []; }
}

function isAgentInDepartment(agentName) {
  // Load from AGENTS.md
  const agentsFile = path.join(AGENT_TRACKER_DIR, 'AGENTS.md');
  if (!fs.existsSync(agentsFile)) return null;
  const content = fs.readFileSync(agentsFile, 'utf-8');
  // Find the department heading above this agent
  const lines = content.split('\n');
  let currentDept = null;
  for (const line of lines) {
    if (line.startsWith('## ')) currentDept = line.replace('## ', '').trim();
    if (line.includes('|') && line.includes(agentName)) return currentDept;
  }
  return null;
}

// ── Agent guesser ─────────────────────────────────────────────────────────
// Since Claude Code doesn't label agents in sessions, we infer from context
const AGENT_KEYWORDS = [
  { name: 'Research-Agent', keywords: ['research', 'trend', 'competitor', 'firecrawl', 'notebooklm'] },
  { name: 'Content-Agent', keywords: ['content', 'write', 'post', 'article', 'seo', 'keyword'] },
  { name: 'Marketing-Agent', keywords: ['marketing', 'campaign', 'publish', 'woopsocial', 'channel'] },
  { name: 'Sales-Agent', keywords: ['sales', 'revenue', 'price', 'gumroad', 'etsy', 'affiliate'] },
  { name: 'Automation-Agent', keywords: ['automation', 'script', 'pipeline', 'deploy', 'cron'] },
  { name: 'Operations-Agent', keywords: ['ops', 'governance', 'audit', 'compliance', 'sla'] },
  { name: 'Product-Agent', keywords: ['product', 'roadmap', 'feature', 'blueprint'] },
  { name: 'Finance-Agent', keywords: ['finance', 'revenue', 'cost', 'p&l', 'budget'] },
  { name: 'Support-Agent', keywords: ['support', 'ticket', 'refund', 'customer', 'help'] },
];

function guessAgent(displayText, filePath) {
  const text = (displayText || '') + ' ' + (filePath || '');
  const lower = text.toLowerCase();

  let best = { name: 'Claude', score: 0 };
  for (const agent of AGENT_KEYWORDS) {
    let score = 0;
    for (const kw of agent.keywords) {
      if (lower.includes(kw)) score += 1;
    }
    if (score > best.score) best = { name: agent.name, score };
  }

  // If the command is a file in Business-OS directories, infer from path
  if (filePath) {
    if (filePath.includes('Agents/Research')) return 'Research-Agent';
    if (filePath.includes('Agents/Content')) return 'Content-Agent';
    if (filePath.includes('Agents/Marketing')) return 'Marketing-Agent';
    if (filePath.includes('Agents/Sales')) return 'Sales-Agent';
    if (filePath.includes('Agents/Automation')) return 'Automation-Agent';
    if (filePath.includes('Agents/Product')) return 'Product-Agent';
  }

  return best.name;
}

// ── Activity classification ──────────────────────────────────────────────
function classifyActivity(line) {
  const text = line.display || '';

  if (text.startsWith('!') || text.startsWith('bash') || text.startsWith('python')) {
    return { type: 'bash', icon: '🖥️', label: 'Bash Command' };
  }
  if (text.includes('/api/') || text.includes('curl')) {
    return { type: 'api', icon: '📡', label: 'API Call' };
  }
  if (text.includes('.md') || text.includes('Read') || text.includes('cat')) {
    return { type: 'read', icon: '📖', label: 'File Read' };
  }
  if (text.includes('Write') || text.includes('Edit') || text.includes('echo >') || text.includes('> ')) {
    return { type: 'write', icon: '✏️', label: 'File Write' };
  }
  if (text.includes('git')) {
    return { type: 'git', icon: '🔀', label: 'Git Op' };
  }
  if (text.includes('npm') || text.includes('node')) {
    return { type: 'node', icon: '📦', label: 'Node.js' };
  }
  if (text.includes('mcp') || text.includes('claude mcp')) {
    return { type: 'mcp', icon: '🔌', label: 'MCP Config' };
  }
  return { type: 'prompt', icon: '💬', label: 'User Prompt' };
}

// ── Express app setup ──────────────────────────────────────────────────────
const app = express();
app.use(express.json());
const server = http.createServer(app);

// ── WebSocket server ──────────────────────────────────────────────────────
const wss = new WebSocketServer({ server });
wss.on('connection', (ws) => {
  wssClients.add(ws);
  console.log(`[ws] client connected (${wssClients.size} total)`);

  // Send initial state snapshot
  const sessions = readAllSessions();
  const currentAgent = readCurrentAgent();
  const agentHistory = readAgentHistory(10);
  ws.send(JSON.stringify({ type: 'INIT', data: { sessions, historyPosition, currentAgent, agentHistory }, timestamp: Date.now() }));

  ws.on('close', () => {
    wssClients.delete(ws);
    console.log(`[ws] client disconnected (${wssClients.size} total)`);
  });

  ws.on('error', () => wssClients.delete(ws));
});

// ── File system watchers ──────────────────────────────────────────────────

// 1. Watch history.jsonl for new user prompts and commands
let watchTimer = null;
fs.watch(HISTORY_FILE, (eventType) => {
  if (eventType !== 'change') return;
  // Debounce rapid writes
  if (watchTimer) clearTimeout(watchTimer);
  watchTimer = setTimeout(() => {
    const lines = readNewHistoryLines();
    for (const line of lines) {
      const activity = classifyActivity(line);
      const agent = guessAgent(line.display, line.project);
      broadcast('ACTIVITY', {
        id: `${line.timestamp}-${Math.random().toString(36).slice(2, 6)}`,
        timestamp: line.timestamp,
        time: new Date(line.timestamp).toLocaleTimeString(),
        display: line.display ? line.display.substring(0, 300) : '',
        project: line.project || '',
        sessionId: line.sessionId || '',
        agent,
        ...activity,
      });
    }
  }, 100);
});

// 2. Watch sessions directory for status changes
chokidar.watch(SESSIONS_DIR, { ignoreInitial: false, depth: 0 }).on('all', (event, filePath) => {
  if (!filePath.endsWith('.json')) return;
  setTimeout(() => {
    const sessions = readAllSessions();
    broadcast('SESSIONS', { sessions });
  }, 200);
});

// 3. Watch file-history for file operations
chokidar.watch(FILE_HISTORY_DIR, { depth: 2, ignoreInitial: true }).on('add', (filePath) => {
  // Extract sessionId from path: file-history/<sessionId>/<fileHash>
  const parts = filePath.replace(/\\/g, '/').split('/');
  const fhIndex = parts.findIndex(p => p === 'file-history');
  if (fhIndex === -1 || parts.length < fhIndex + 3) return;
  const sessionId = parts[fhIndex + 1];
  const fileHash = parts[fhIndex + 2];

  try {
    const content = fs.readFileSync(filePath, 'utf-8');
    const lines = content.split('\n').length;
    const isCreate = fileHash.includes('@v1');
    broadcast('FILE_OP', {
      sessionId,
      fileHash,
      version: fileHash.includes('@v') ? fileHash.split('@v')[1] : '?',
      isCreate,
      lines,
      preview: content.substring(0, 150),
      size: content.length,
      source: 'watch'
    });
  } catch { /* skip */ }
});

// 4. Watch Agent-Tracker for shift changes
if (fs.existsSync(AGENT_CURRENT_FILE)) {
  fs.watch(AGENT_CURRENT_FILE, (eventType) => {
    if (eventType !== 'change') return;
    setTimeout(() => {
      const current = readCurrentAgent();
      if (current) broadcast('AGENT_SHIFT', current);
    }, 100);
  });
}

// 5. Watch Agent-Tracker history for new entries
if (fs.existsSync(AGENT_HISTORY_FILE)) {
  fs.watch(AGENT_HISTORY_FILE, (eventType) => {
    if (eventType !== 'change') return;
    setTimeout(() => {
      const history = readAgentHistory(10);
      broadcast('AGENT_HISTORY', { history });
    }, 150);
  });
}

// ── Periodic session poll (backup) ────────────────────────────────────────
setInterval(() => {
  const sessions = readAllSessions();
  broadcast('SESSIONS', { sessions });
}, 5000);

// ── Agent Shift API ───────────────────────────────────────────────────────

// POST /api/agent/start — Start a shift as an agent
app.post('/api/agent/start', (req, res) => {
  const { agent, task } = req.body;
  if (!agent) return res.status(400).json({ error: 'Agent name is required' });

  const department = isAgentInDepartment(agent) || 'General';
  const now = Date.now();
  const nowISO = new Date().toISOString();
  const shiftId = `shift-${now}-${agent.replace(/[^a-zA-Z0-9]/g, '')}`;

  // Read current state to build history entry
  const current = readCurrentAgent();
  const endedAt = current?.agent ? Date.now() : null;

  // Write history entry for the previous shift
  if (current?.agent && current.shiftId) {
    const historyEntry = {
      ...current,
      endedAt,
      endedAtISO: new Date().toISOString(),
      duration: endedAt ? (endedAt - new Date(current.startedAt)) : null
    };
    try {
      fs.appendFileSync(AGENT_HISTORY_FILE, JSON.stringify(historyEntry) + '\n');
    } catch (e) { /* ignore */ }
  }

  // Write new current state
  const state = {
    agent,
    department,
    task: task || null,
    status: 'working',
    startedAt: now,
    startedAtISO: nowISO,
    shiftId,
    lastHeartbeat: now,
    totalShiftsToday: (current?.totalShiftsToday || 0) + 1
  };

  try {
    fs.writeFileSync(AGENT_CURRENT_FILE, JSON.stringify(state, null, 2));
    broadcast('AGENT_SHIFT', state);
    res.json(state);
  } catch (e) {
    res.status(500).json({ error: e.message });
  }
});

// POST /api/agent/stop — End the current shift
app.post('/api/agent/stop', (req, res) => {
  const current = readCurrentAgent();
  if (!current?.agent) return res.json({ agent: null, status: 'idle' });

  const now = Date.now();
  const historyEntry = {
    ...current,
    endedAt: now,
    endedAtISO: new Date().toISOString(),
    duration: now - current.startedAt
  };

  try {
    fs.appendFileSync(AGENT_HISTORY_FILE, JSON.stringify(historyEntry) + '\n');
  } catch (e) { /* ignore */ }

  const idleState = { agent: null, department: null, task: null, status: 'idle', startedAt: null, startedAtISO: null, shiftId: null, lastHeartbeat: null, totalShiftsToday: current.totalShiftsToday };
  try {
    fs.writeFileSync(AGENT_CURRENT_FILE, JSON.stringify(idleState, null, 2));
    broadcast('AGENT_SHIFT', idleState);
    res.json(idleState);
  } catch (e) {
    res.status(500).json({ error: e.message });
  }
});

// GET /api/agent/current — Who's on shift right now
app.get('/api/agent/current', (req, res) => {
  const current = readCurrentAgent();
  const history = readAgentHistory(5);
  res.json({ current, recentShifts: history });
});

// GET /api/agent/history — Full shift history for today
app.get('/api/agent/history', (req, res) => {
  const history = readAgentHistory(100);
  // Filter to today's shifts
  const today = new Date().toDateString();
  const todayHistory = history.filter(h => {
    const d = h.startedAtISO ? new Date(h.startedAtISO).toDateString() : null;
    return d === today;
  });
  res.json({ shifts: todayHistory, count: todayHistory.length });
});

// GET /api/agent/departments — All departments and their agents
app.get('/api/agent/departments', (req, res) => {
  const agentsFile = path.join(AGENT_TRACKER_DIR, 'AGENTS.md');
  if (!fs.existsSync(agentsFile)) return res.json({ departments: [] });
  const content = fs.readFileSync(agentsFile, 'utf-8');
  const lines = content.split('\n');
  const departments = [];
  let currentDept = null;
  let currentAgents = [];
  for (const line of lines) {
    if (line.startsWith('## ')) {
      if (currentDept && currentAgents.length) {
        departments.push({ department: currentDept, agents: currentAgents });
      }
      currentDept = line.replace('## ', '').trim();
      currentAgents = [];
    }
    if (line.trim().startsWith('|') && !line.includes('---') && !line.includes('Agent | Role')) {
      const cells = line.split('|').map(c => c.trim()).filter(c => c);
      if (cells.length >= 2) currentAgents.push({ name: cells[0], role: cells[1] });
    }
  }
  if (currentDept && currentAgents.length) departments.push({ department: currentDept, agents: currentAgents });
  res.json({ departments });
});

// ── Static files ──────────────────────────────────────────────────────────
app.use(express.static(path.join(__dirname, 'public')));

// ── REST endpoints ───────────────────────────────────────────────────────

// GET /api/sessions — snapshot of all sessions
app.get('/api/sessions', (req, res) => {
  res.json({ sessions: readAllSessions() });
});

// GET /api/history/recent — last 50 history entries for initial load
app.get('/api/history/recent', (req, res) => {
  try {
    if (!fs.existsSync(HISTORY_FILE)) return res.json({ entries: [] });
    const content = fs.readFileSync(HISTORY_FILE, 'utf-8');
    const lines = content.split('\n').filter(l => l.trim()).slice(-50);
    const entries = lines.map(l => {
      try { return JSON.parse(l); } catch { return null; }
    }).filter(Boolean).reverse();
    res.json({ entries });
  } catch (e) {
    res.status(500).json({ error: e.message });
  }
});

// GET /api/info — system info
app.get('/api/info', (req, res) => {
  res.json({
    claudeDir: CLAUDE_DIR,
    projectRoot: PROJECT_ROOT,
    historyFile: HISTORY_FILE,
    sessionsDir: SESSIONS_DIR,
    wssClients: wssClients.size,
    uptime: process.uptime(),
    platform: process.platform,
    nodeVersion: process.version
  });
});

// ── SPA fallback ──────────────────────────────────────────────────────────
app.use((req, res, next) => {
  if (req.path.startsWith('/api/')) return next();
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// ── Start ─────────────────────────────────────────────────────────────────
server.listen(PORT, '0.0.0.0', () => {
  console.log(`
╔══════════════════════════════════════════════════════════════════╗
║           Business-OS Claude Code Observatory                   ║
╠══════════════════════════════════════════════════════════════════╣
║  Dashboard:  http://localhost:${PORT}                              ║
║  Sessions:   🔍 watching ${CLAUDE_DIR}              ║
║  WS Clients: 0 (server ready)                                    ║
╚══════════════════════════════════════════════════════════════════╝
`);

  // Initial index of file-history
  indexFileHistory();
});

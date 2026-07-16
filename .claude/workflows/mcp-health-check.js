export const meta = {
  name: 'mcp-health-check',
  description: 'Test every MCP server and report which are working, broken, or need attention.',
  phases: [
    { title: 'Test Network MCPs', detail: 'Test Firecrawl, WoopSocial, Buffer, GitHub API' },
    { title: 'Test Local MCPs', detail: 'Test Playwright, Chrome DevTools, NotebookLM' },
    { title: 'Verify Config', detail: 'Check .mcp.json and env vars' },
    { title: 'Report', detail: 'Compile findings' },
  ],
}

phase('Test Network MCPs')

const firecrawl = await agent('Test Firecrawl: source /dev/stdin <<< "$(grep FIRECRAWL_API_KEY /c/Users/tnduk/Business-OS/.env | sed "s/^/export /")" then curl -s -X POST https://api.firecrawl.dev/v1/search -H "Authorization: Bearer $FIRECRAWL_API_KEY" -H "Content-Type: application/json" -d \'{"query":"test","limit":1}\' | head -c 200. Report success:true or error.', { label: 'firecrawl', phase: 'Test Network MCPs', schema: { type: 'object', properties: { status: { type: 'string', enum: ['WORKING', 'BROKEN'] }, detail: { type: 'string' } }, required: ['status', 'detail'] } })

const woop = await agent('Test WoopSocial: source /dev/stdin <<< "$(grep WOOP_API_KEY /c/Users/tnduk/Business-OS/.env | sed "s/^/export /")" then curl -s https://api.woopsocial.com/health -H "x-api-key: $WOOP_API_KEY". Report if it returns Hello from WoopSocial or an error.', { label: 'woopsocial', phase: 'Test Network MCPs', schema: { type: 'object', properties: { status: { type: 'string', enum: ['WORKING', 'BROKEN'] }, detail: { type: 'string' } }, required: ['status', 'detail'] } })

const buffer = await agent('Test Buffer: curl -s -o /dev/null -w "%{http_code}" -X POST https://mcp.buffer.com/mcp -H "Authorization: Bearer ZrtrFEtMA4BdVpchNaY6mlAVcqecUchHFBmsdN1uFGs" -H "Content-Type: application/json" -d \'{"jsonrpc":"2.0","id":1,"method":"listResources","params":{}}\'. Report HTTP status code. 200=working, 401=expired, 406=needs-streamable-http.', { label: 'buffer', phase: 'Test Network MCPs', schema: { type: 'object', properties: { status: { type: 'string', enum: ['WORKING', 'BROKEN'] }, detail: { type: 'string' } }, required: ['status', 'detail'] } })

const githubToken = await agent('Test GitHub API: source /dev/stdin <<< "$(grep GITHUB_TOKEN /c/Users/tnduk/Business-OS/.env | sed "s/^/export /")" then curl -s -H "Authorization: token $GITHUB_TOKEN" -H "Accept: application/vnd.github.v3+json" https://api.github.com/repos/luvz1/Business-OS | head -c 200. Report if API returned repo data or error.', { label: 'github-api', phase: 'Test Network MCPs', schema: { type: 'object', properties: { status: { type: 'string', enum: ['WORKING', 'BROKEN'] }, detail: { type: 'string' } }, required: ['status', 'detail'] } })

phase('Test Local MCPs')

const ghMcp = await agent('Verify GitHub MCP config in .mcp.json: grep "GITHUB_TOKEN" /c/Users/tnduk/Business-OS/.mcp.json. Report if the token is hardcoded there or uses ${GITHUB_TOKEN} template. Note: stdio MCP child processes inherit the shell env (not .env), so templates only work for HTTP-type MCPs.', { label: 'github-mcp-config', phase: 'Test Local MCPs', schema: { type: 'object', properties: { status: { type: 'string', enum: ['OK', 'ISSUE'] }, detail: { type: 'string' } }, required: ['status', 'detail'] } })

const noteLm = await agent('Check NotebookLM: get_health via the notebooklm-mcp tool. Report if authenticated or needs setup_auth.', { label: 'notebooklm', phase: 'Test Local MCPs', schema: { type: 'object', properties: { status: { type: 'string', enum: ['OK', 'NEEDS_AUTH', 'UNKNOWN'] }, detail: { type: 'string' } }, required: ['status', 'detail'] } })

const gscStatus = await agent('Check GSC: npx -y suganthan-gsc-mcp --help 2>&1 | head -3. Check site_snapshot via the gsc MCP. Current GSC_SITE_URL config is https://blueprintstudios.site/. If insufficient permissions, user must add OAuth account as Owner in search.google.com.', { label: 'gsc-diagnosis', phase: 'Test Local MCPs', schema: { type: 'object', properties: { status: { type: 'string', enum: ['WORKING', 'CONFIG_ISSUE', 'NEEDS_MANUAL_FIX'] }, detail: { type: 'string' }, fix: { type: 'string' } }, required: ['status', 'detail', 'fix'] } })

const muapiStatus = await agent('Check muapi CLI: npx muapi-cli --version 2>&1. Report version or not found.', { label: 'muapi-check', phase: 'Test Local MCPs', schema: { type: 'object', properties: { status: { type: 'string', enum: ['INSTALLED', 'NOT_FOUND'] }, version: { type: 'string' } }, required: ['status', 'version'] } })

phase('Verify Config')
const configCheck = await agent('Run: cd /c/Users/tnduk/Business-OS && python Scripts/validate_config_boundary.py 2>&1. Report PASS or FAIL with detail.', { label: 'config-boundary', phase: 'Verify Config', schema: { type: 'object', properties: { status: { type: 'string', enum: ['PASS', 'FAIL'] }, detail: { type: 'string' } }, required: ['status', 'detail'] } })

phase('Report')
const results = [
  { mcp: 'Firecrawl', ...firecrawl },
  { mcp: 'WoopSocial', ...woop },
  { mcp: 'GitHub API (direct)', ...githubToken },
  { mcp: 'GitHub MCP config', ...ghMcp },
  { mcp: 'Buffer', ...buffer },
  { mcp: 'NotebookLM', ...noteLm },
  { mcp: 'GSC', ...gscStatus },
  { mcp: 'muapi', ...muapiStatus },
]

log('\n═══════════════════════════════════════════')
log('        MCP HEALTH CHECK REPORT')
log('═══════════════════════════════════════════\n')

let working = 0, broken = 0, needsFix = 0
for (const r of results) {
  const icon = r.status === 'WORKING' || r.status === 'OK' || r.status === 'INSTALLED' || r.status === 'PASS' ? '✅' : r.status === 'BROKEN' || r.status === 'FAIL' ? '❌' : '⚠️'
  if (r.status === 'WORKING' || r.status === 'OK' || r.status === 'INSTALLED') working++
  else if (r.status === 'BROKEN' || r.status === 'FAIL') broken++
  else needsFix++
  log(`${icon} ${r.mcp}: ${r.status} — ${r.detail}`)
  if (r.fix) log(`   🔧 Fix: ${r.fix}`)
}

log(`\n📊 Summary: ${results.length} MCPs | ✅ ${working} working | ❌ ${broken} broken | ⚠️ ${needsFix} need attention`)
log(`📁 Config boundary: ${configCheck.status} — ${configCheck.detail}`)

log('\n═══════════════════════════════════════════')
log('        NEXT STEPS')
log('═══════════════════════════════════════════\n')
if (broken > 0) log('1. Fix broken MCPs (listed with ❌ above)')
if (needsFix > 0) log('2. Address attention-needed items (listed with ⚠️ above)')
log('3. Run this workflow daily: /workflow mcp-health-check')
log('4. Or run: python Scripts/check_mcp_health.py (standalone)')

return {
  results,
  configBoundary: configCheck,
  summary: { total: results.length, working, broken, needsAttention: needsFix },
}

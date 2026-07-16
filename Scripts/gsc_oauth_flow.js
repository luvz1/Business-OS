#!/usr/bin/env node
/**
 * GSC OAuth Flow Helper
 * Opens browser, catches OAuth callback on port 3847, exchanges code for tokens.
 */
const http = require("http");
const https = require("https");
const fs = require("fs");
const path = require("path");
const { exec } = require("child_process");

const CLIENT_ID = "300128230368-2ogfhsuti4921fs2ukpdfk3o3k7rv47a.apps.googleusercontent.com";
const CLIENT_SECRET = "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";
const REDIRECT_URI = "http://127.0.0.1:3847";
const TOKEN_PATH = path.join(require("os").homedir(), ".gsc-mcp", "oauth-token.json");

const SCOPES = [
  "https://www.googleapis.com/auth/webmasters.readonly",
  "https://www.googleapis.com/auth/webmasters",
];

const authUrl = `https://accounts.google.com/o/oauth2/auth?` +
  `client_id=${encodeURIComponent(CLIENT_ID)}` +
  `&redirect_uri=${encodeURIComponent(REDIRECT_URI)}` +
  `&response_type=code` +
  `&scope=${encodeURIComponent(SCOPES.join(" "))}` +
  `&access_type=offline` +
  `&prompt=consent`;

console.log("Starting callback server on http://127.0.0.1:3847 ...");

const server = http.createServer((req, res) => {
  const url = new URL(req.url || "/", `http://localhost:3847`);
  const code = url.searchParams.get("code");
  const error = url.searchParams.get("error");

  if (error) {
    res.writeHead(200, { "Content-Type": "text/html" });
    res.end("<html><body><h2>Authentication failed: " + error + "</h2><p>Close this tab.</p></body></html>");
    console.error("OAuth error:", error);
    process.exit(1);
    return;
  }

  if (code) {
    console.log("Authorization code received! Exchanging for tokens...");
    res.writeHead(200, { "Content-Type": "text/html" });
    res.end("<html><body><h2>Authentication successful!</h2><p>You can close this tab and return to Claude Code.</p></body></html>");

    // Exchange code for tokens
    const tokenData = JSON.stringify({
      code,
      client_id: CLIENT_ID,
      client_secret: CLIENT_SECRET,
      redirect_uri: REDIRECT_URI,
      grant_type: "authorization_code",
    });

    const tokenReq = https.request("https://oauth2.googleapis.com/token", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Content-Length": Buffer.byteLength(tokenData),
      },
    }, (res) => {
      let body = "";
      res.on("data", (chunk) => body += chunk);
      res.on("end", () => {
        try {
          const tokens = JSON.parse(body);
          if (tokens.error) {
            console.error("Token exchange failed:", tokens.error, tokens.error_description);
            process.exit(1);
            return;
          }

          // Add expiry_date
          tokens.expiry_date = Date.now() + (tokens.expires_in || 3600) * 1000;

          // Ensure token directory exists
          const tokenDir = path.dirname(TOKEN_PATH);
          if (!fs.existsSync(tokenDir)) {
            fs.mkdirSync(tokenDir, { recursive: true });
          }

          fs.writeFileSync(TOKEN_PATH, JSON.stringify(tokens, null, 2), "utf8");
          console.log("SUCCESS: OAuth token saved to", TOKEN_PATH);
          console.log("Token includes refresh_token:", !!tokens.refresh_token);
          console.log("Expires:", new Date(tokens.expiry_date).toISOString());
          server.close();
          process.exit(0);
        } catch (e) {
          console.error("Failed to parse token response:", body);
          console.error(e);
          process.exit(1);
        }
      });
    });

    tokenReq.write(tokenData);
    tokenReq.end();
    return;
  }

  // No code or error — show the auth page
  res.writeHead(400, { "Content-Type": "text/html" });
  res.end("Missing code parameter");
});

server.listen(3847, "127.0.0.1", () => {
  console.log("Callback server ready. Opening browser...");

  // Try Edge on Windows
  const edgePath = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";
  const edgePath2 = "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe";

  if (fs.existsSync(edgePath)) {
    exec(`"${edgePath}" "${authUrl}"`);
  } else if (fs.existsSync(edgePath2)) {
    exec(`"${edgePath2}" "${authUrl}"`);
  } else {
    // Fallback: try 'start' or 'open'
    exec(`start msedge "${authUrl}"`, { shell: "cmd.exe" }, (err) => {
      if (err) {
        console.log("Could not auto-open Edge. Please visit this URL manually:");
        console.log(authUrl);
      }
    });
  }
});

server.on("error", (err) => {
  console.error("Server error:", err);
  process.exit(1);
});

// Timeout after 3 minutes
setTimeout(() => {
  console.error("Timed out waiting for OAuth callback (3 minutes).");
  server.close();
  process.exit(1);
}, 180000);

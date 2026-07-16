#!/usr/bin/env node
/**
 * GSC OAuth + List Sites
 * Run OAuth flow, then list all Search Console sites for that account.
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

const authUrl = `https://accounts.google.com/o/oauth2/auth?` +
  `client_id=${encodeURIComponent(CLIENT_ID)}` +
  `&redirect_uri=${encodeURIComponent(REDIRECT_URI)}` +
  `&response_type=code` +
  `&scope=${encodeURIComponent("https://www.googleapis.com/auth/webmasters.readonly https://www.googleapis.com/auth/webmasters")}` +
  `&access_type=offline` +
  `&prompt=consent`;

console.log("=== GSC OAuth Flow ===");
console.log("Starting callback server on http://127.0.0.1:3847 ...");

const server = http.createServer((req, res) => {
  const url = new URL(req.url || "/", `http://localhost:3847`);
  const code = url.searchParams.get("code");
  const error = url.searchParams.get("error");

  if (error) {
    res.writeHead(200, { "Content-Type": "text/html" });
    res.end("<html><body><h2>Auth failed: " + error + "</h2></body></html>");
    console.error("OAuth error:", error);
    process.exit(1);
    return;
  }

  if (code) {
    console.log("Authorization code received! Exchanging for tokens...");
    res.writeHead(200, { "Content-Type": "text/html" });
    res.end("<html><body><h2>Authentication successful!</h2><p>Close this tab.</p></body></html>");

    // Exchange code for tokens
    const tokenData = JSON.stringify({
      code, client_id: CLIENT_ID, client_secret: CLIENT_SECRET,
      redirect_uri: REDIRECT_URI, grant_type: "authorization_code",
    });

    const tokenReq = https.request("https://oauth2.googleapis.com/token", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Content-Length": Buffer.byteLength(tokenData) },
    }, (res) => {
      let body = "";
      res.on("data", chunk => body += chunk);
      res.on("end", () => {
        const tokens = JSON.parse(body);
        if (tokens.error) {
          console.error("Token exchange failed:", tokens.error, tokens.error_description);
          process.exit(1);
          return;
        }
        tokens.expiry_date = Date.now() + (tokens.expires_in || 3600) * 1000;
        const tokenDir = path.dirname(TOKEN_PATH);
        if (!fs.existsSync(tokenDir)) fs.mkdirSync(tokenDir, { recursive: true });
        fs.writeFileSync(TOKEN_PATH, JSON.stringify(tokens, null, 2), "utf8");
        console.log("\n=== Token saved ===");

        // Now list sites
        console.log("\n=== Listing GSC Sites for this account ===");
        const listReq = https.request("https://www.googleapis.com/webmasters/v3/sites", {
          method: "GET",
          headers: { "Authorization": "Bearer " + tokens.access_token },
        }, (res2) => {
          let body2 = "";
          res2.on("data", chunk => body2 += chunk);
          res2.on("end", () => {
            try {
              const data = JSON.parse(body2);
              if (data.siteEntry && data.siteEntry.length > 0) {
                console.log("Sites in this account:");
                data.siteEntry.forEach(s => {
                  console.log(`  - ${s.siteUrl}  (permission: ${s.permissionLevel})`);
                });
              } else {
                console.log("No sites found in this account.");
                console.log("Full response:", JSON.stringify(data, null, 2));
              }
            } catch (e) {
              console.log("Failed to parse list response:", body2);
            }
            server.close();
            process.exit(0);
          });
        });
        listReq.end();
      });
    });
    tokenReq.write(tokenData);
    tokenReq.end();
    return;
  }

  res.writeHead(400, { "Content-Type": "text/html" });
  res.end("Missing code parameter");
});

server.listen(3847, "127.0.0.1", () => {
  console.log("Callback server ready. Opening browser...");
  const edgePaths = [
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
  ];
  let opened = false;
  for (const ep of edgePaths) {
    if (fs.existsSync(ep)) {
      exec(`"${ep}" "${authUrl}"`);
      opened = true;
      break;
    }
  }
  if (!opened) {
    exec(`start msedge "${authUrl}"`, { shell: "cmd.exe" });
  }
  console.log("\nIf browser doesn't open, visit:");
  console.log(authUrl);
});

server.on("error", (err) => {
  console.error("Server error:", err);
  process.exit(1);
});
setTimeout(() => { console.error("Timed out (3 min)."); server.close(); process.exit(1); }, 180000);

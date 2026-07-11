// GSC OAuth setup — triggers browser-based Google OAuth flow
const oauth = require("C:\\Users\\tnduk\\AppData\\Roaming\\npm\\node_modules\\suganthan-gsc-mcp\\dist\\oauth.js");
const path = require("path");
const fs = require("fs");

async function main() {
  console.error("Starting GSC OAuth flow...");
  console.error(`Using secrets file: ${process.env.GSC_OAUTH_SECRETS_FILE}`);
  console.error("");
  console.error("=== IMPORTANT ===");
  console.error("When the browser opens, SIGN IN AS: ntiagu2@gmail.com");
  console.error("This account owns Search Console for blueprintstudios.site");
  console.error("=================");

  try {
    const client = await oauth.authenticateWithOAuth();
    console.error("OAuth authentication completed successfully!");
    console.error("Token cached at ~/.gsc-mcp/oauth-token.json");
    process.exit(0);
  } catch (err) {
    console.error(`Authentication failed: ${err.message}`);
    process.exit(1);
  }
}

main();

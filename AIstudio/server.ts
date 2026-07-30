import express from "express";
import { createProxyMiddleware } from "http-proxy-middleware";
import { spawn } from "child_process";
import http from "http";

const PORT = 3000;
const STREAMLIT_PORT = 8501;

// 1. Spawn Streamlit process in background
console.log("[Server] Spawning Streamlit process...");
const streamlit = spawn("streamlit", [
  "run", "app.py",
  "--server.port", STREAMLIT_PORT.toString(),
  "--server.address", "127.0.0.1",
  "--server.headless", "true",
  "--server.enableCORS", "false",
  "--server.enableXsrfProtection", "false"
], {
  stdio: ["ignore", "pipe", "pipe"],
  env: { ...process.env, PYTHONUNBUFFERED: "1" }
});

streamlit.stdout.on("data", (data) => {
  console.log(`[Streamlit] ${data.toString().trim()}`);
});

streamlit.stderr.on("data", (data) => {
  const str = data.toString().trim();
  if (str.includes("Traceback") || str.includes("Error:") || str.includes("Exception") || str.includes("CRITICAL") || str.includes("FATAL")) {
    console.error(`[Streamlit Error] ${str}`);
  } else {
    console.log(`[Streamlit] ${str}`);
  }
});

streamlit.on("close", (code) => {
  console.log(`[Streamlit] Process exited with code ${code}`);
});

// 2. Setup Express server
const app = express();

// 3. Create HTTP Proxy Middleware for Streamlit (supporting WebSockets)
const streamlitProxy = createProxyMiddleware({
  target: `http://127.0.0.1:${STREAMLIT_PORT}`,
  ws: true, // Enable WebSocket proxying for Streamlit _stcore/stream
  changeOrigin: true,
  on: {
    error: (err, req, res: any) => {
      if (res && 'writeHead' in res) {
        res.writeHead(502, { "Content-Type": "text/html" });
        res.end("<h3>A carregar o Assistente TJR Trading (Streamlit)... Por favor aguarde alguns segundos.</h3>");
      }
    }
  }
});

app.use("/", streamlitProxy);

const server = http.createServer(app);

// Handle WebSockets upgrade
server.on("upgrade", (req, socket: any, head) => {
  if (typeof (streamlitProxy as any).upgrade === "function") {
    (streamlitProxy as any).upgrade(req, socket, head);
  }
});

server.listen(PORT, "0.0.0.0", () => {
  console.log(`[Server] Proxy server listening on http://0.0.0.0:${PORT} -> Streamlit on port ${STREAMLIT_PORT}`);
});

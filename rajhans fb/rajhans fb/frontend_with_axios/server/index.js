import express from "express";
import { createProxyMiddleware } from "http-proxy-middleware";
import cors from "cors";
import { handleDemo } from "./routes/demo.js";

export function createServer() {
  const app = express();

  // Middleware
  app.use(cors());
  app.use(express.json());
  app.use(express.urlencoded({ extended: true }));

  // Proxy /api to backend (set BACKEND_URL env var)
  const apiTarget = process.env.BACKEND_URL || process.env.VITE_API_URL || "http://localhost:8000";
  app.use('/api', createProxyMiddleware({ target: apiTarget, changeOrigin: true, secure: false }));

  // Example API routes
  app.get("/api/ping", (_req, res) => {
    res.json({ message: "Hello from Express server v2!" });
  });

  app.get("/api/demo", handleDemo);

  return app;
}

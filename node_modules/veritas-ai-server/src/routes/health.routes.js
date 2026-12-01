import { Router } from 'express';
import mongoose from 'mongoose';

const router = Router();
router.get('/health', (_req, res) => {
  res.json({ success: true, service: 'veritas-api', status: 'healthy', timestamp: new Date().toISOString() });
});

router.get('/system/status', async (_req, res) => {
  const aiBase = process.env.AI_SERVICE_URL || 'http://127.0.0.1:8000';
  let ai = 'offline';
  try {
    const response = await fetch(`${aiBase}/health`, { signal: AbortSignal.timeout(1800) });
    if (response.ok) ai = 'online';
  } catch { /* AI service may not be started yet. */ }

  res.json({
    success: true,
    services: {
      api: 'online',
      database: mongoose.connection.readyState === 1 ? 'connected' : 'disconnected',
      ai
    },
    timestamp: new Date().toISOString()
  });
});
export default router;

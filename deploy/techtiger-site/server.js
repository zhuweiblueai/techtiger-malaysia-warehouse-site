const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = __dirname;
const DATA_DIR = path.join(ROOT, 'data');
const LEADS_FILE = path.join(DATA_DIR, 'leads.ndjson');
const PORT = Number(process.env.PORT || 3000);
const HOST = process.env.HOST || '127.0.0.1';

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
};

function sendJson(res, code, body) {
  res.writeHead(code, {
    'Content-Type': MIME['.json'],
    'Cache-Control': 'no-store',
  });
  res.end(JSON.stringify(body));
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let data = '';
    req.on('data', (chunk) => {
      data += chunk;
      if (data.length > 2 * 1024 * 1024) {
        reject(new Error('Payload too large'));
        req.destroy();
      }
    });
    req.on('end', () => resolve(data));
    req.on('error', reject);
  });
}

function validateLead(payload) {
  const required = ['company', 'contactName', 'email', 'monthlyVolume'];
  for (const key of required) {
    if (!payload[key] || String(payload[key]).trim() === '') {
      return `${key} is required`;
    }
  }

  const email = String(payload.email);
  if (!/^\S+@\S+\.\S+$/.test(email)) {
    return 'email format is invalid';
  }

  return null;
}

function appendLead(lead) {
  fs.mkdirSync(DATA_DIR, { recursive: true });
  fs.appendFileSync(LEADS_FILE, JSON.stringify(lead) + '\n', 'utf8');
}

function safePath(urlPath) {
  const normalized = path.normalize(urlPath).replace(/^\/+/, '');
  const resolved = path.join(ROOT, normalized);
  if (!resolved.startsWith(ROOT)) return null;
  return resolved;
}

function serveStatic(req, res) {
  let urlPath = req.url.split('?')[0];
  if (urlPath === '/') urlPath = '/index.html';

  const target = safePath(urlPath);
  if (!target) {
    sendJson(res, 400, { error: 'Bad request' });
    return;
  }

  fs.stat(target, (err, stats) => {
    if (err || !stats.isFile()) {
      sendJson(res, 404, { error: 'Not found' });
      return;
    }

    const ext = path.extname(target).toLowerCase();
    const type = MIME[ext] || 'application/octet-stream';

    res.writeHead(200, { 'Content-Type': type });
    fs.createReadStream(target).pipe(res);
  });
}

const server = http.createServer(async (req, res) => {
  if (req.method === 'POST' && req.url.split('?')[0] === '/api/lead') {
    try {
      const raw = await readBody(req);
      const payload = JSON.parse(raw || '{}');
      const error = validateLead(payload);

      if (error) {
        sendJson(res, 400, { error });
        return;
      }

      const lead = {
        company: String(payload.company || '').trim(),
        contactName: String(payload.contactName || '').trim(),
        email: String(payload.email || '').trim(),
        phone: String(payload.phone || '').trim(),
        monthlyVolume: String(payload.monthlyVolume || '').trim(),
        channels: String(payload.channels || '').trim(),
        message: String(payload.message || '').trim(),
        sourcePage: String(payload.sourcePage || '').trim(),
        createdAt: new Date().toISOString(),
        ip: req.socket.remoteAddress || '',
        userAgent: req.headers['user-agent'] || '',
      };

      appendLead(lead);
      sendJson(res, 200, { ok: true });
    } catch (error) {
      sendJson(res, 400, { error: 'Invalid request payload' });
    }
    return;
  }

  if (req.method === 'GET') {
    serveStatic(req, res);
    return;
  }

  sendJson(res, 405, { error: 'Method not allowed' });
});

server.listen(PORT, HOST, () => {
  console.log(`TECHTIGER site running: http://${HOST}:${PORT}`);
});

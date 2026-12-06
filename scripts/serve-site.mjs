// Loopback-only static server for testing the same subdirectory used by Pages.
import http from 'node:http';
import {readFile, stat} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const prefix = '/TLA-learning-lab/';
const types = {
  '.html': 'text/html', '.json': 'application/json', '.css': 'text/css',
  '.js': 'text/javascript', '.mjs': 'text/javascript',
};
const server = http.createServer(async (request, response) => {
  try {
    if (!['GET', 'HEAD'].includes(request.method)) {
      response.writeHead(405).end();
      return;
    }
    const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
    if (!pathname.startsWith(prefix)) {
      response.writeHead(404).end();
      return;
    }
    const parts = pathname.slice(prefix.length).split('/').filter(Boolean);
    if (parts.some(p => p.startsWith('.') || p.includes('\\') ||
        ['node_modules', 'output'].includes(p))) {
      response.writeHead(404).end();
      return;
    }
    let file = path.resolve(root, ...parts);
    if (!file.startsWith(root + path.sep) && file !== root) {
      response.writeHead(404).end();
      return;
    }
    if ((await stat(file)).isDirectory()) file = path.join(file, 'index.html');
    const content = await readFile(file);
    response.writeHead(200, {
      'Content-Type': (types[path.extname(file)] || 'text/plain') + '; charset=utf-8',
      'Cache-Control': 'no-store',
    });
    response.end(request.method === 'HEAD' ? undefined : content);
  } catch {
    response.writeHead(404).end();
  }
});
server.listen(4173, '127.0.0.1', () => {
  console.log('Learning lab test server: http://127.0.0.1:4173' + prefix);
});
for (const signal of ['SIGTERM', 'SIGINT']) {
  process.on(signal, () => server.close(() => process.exit(0)));
}

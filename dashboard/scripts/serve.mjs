// Serves dist/ for the tests and measurements, compressed as a static host would do it.
// With SITE_URL set to a published address (ending in "/"), nothing is served and that address is used.
import { createReadStream, existsSync, statSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join, normalize } from "node:path";
import { createGzip } from "node:zlib";

const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".woff2": "font/woff2" };

export function serve(folder, port = 0) {
  if (process.env.SITE_URL) return Promise.resolve({ url: process.env.SITE_URL, close: () => {} });
  const server = createServer((request, response) => {
    const path = normalize(decodeURIComponent(request.url.split("?")[0]));
    const file = join(folder, path === "/" ? "index.html" : path);
    if (!file.startsWith(folder) || !existsSync(file) || !statSync(file).isFile()) {
      response.writeHead(404).end();
      return;
    }
    const type = extname(file);
    const zip = type !== ".woff2";
    response.writeHead(200, { "Content-Type": TYPES[type] ?? "application/octet-stream", ...(zip && { "Content-Encoding": "gzip" }) });
    const stream = createReadStream(file);
    (zip ? stream.pipe(createGzip()) : stream).pipe(response);
  });
  return new Promise((done) => server.listen(port, "127.0.0.1", () => done({ url: `http://127.0.0.1:${server.address().port}/`, close: () => server.close() })));
}

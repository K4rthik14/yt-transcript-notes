// Bundle the exported app with the API for a single Worker deployment.
import { build } from "esbuild";
import { readdirSync, readFileSync } from "node:fs";
import { extname } from "node:path";

const types = {
  ".js": "text/javascript",
  ".css": "text/css",
  ".html": "text/html; charset=utf-8",
  ".svg": "image/svg+xml",
  ".woff2": "font/woff2",
  ".txt": "text/plain",
};
const assets = {};
for (const name of readdirSync("out", { recursive: true })) {
  const type = types[extname(name)];
  if (!type) continue;
  assets["/" + name.replaceAll("\\", "/")] = [
    type,
    readFileSync("out/" + name, "base64"),
  ];
}
await build({
  entryPoints: ["worker/index.mjs"],
  bundle: true,
  format: "esm",
  outfile: "dist/server/index.js",
  define: { STATIC_FILES: JSON.stringify(assets) },
  minify: true,
});

// main.ts — entrypoint for the news-image-20261205 entry.
//
// Renders the Saturday 5 December 2026 world-news front page by running
// the pure-stdlib Python renderer (draw.py) and writes the resulting
// 1024x1024 PNG to <MAKEFUN_OUTPUT_DIR>/entry.png (default /output).
// No network, no randomness: the same input always produces the same
// bytes, so repeated runs are byte-identical.

import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? "/output");
const outPath = join(outDir, "entry.png");
const renderer = join(here, "draw.py");

mkdirSync(outDir, { recursive: true });

const run = spawnSync("python3", [renderer, outPath], {
  cwd: here,
  stdio: "inherit",
  env: { ...process.env, PYTHONHASHSEED: "0" },
});

if (run.error) {
  console.error(`failed to start python3: ${run.error.message}`);
  process.exit(1);
}
if (run.status !== 0) {
  console.error(`draw.py exited with status ${run.status}`);
  process.exit(run.status ?? 1);
}
if (!existsSync(outPath)) {
  console.error(`renderer did not produce ${outPath}`);
  process.exit(1);
}

const { size } = statSync(outPath);
console.log(`wrote ${outPath} (${size} bytes)`);

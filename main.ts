// News image entry: the front page is rendered in advance (draw_news.py)
// and shipped as entry.png; this program only places a copy in the output
// directory the grader provides. No network, no randomness, same bytes
// every run.
//
// Local run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { join, resolve } from "node:path";

const here = resolve(import.meta.dirname ?? ".");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = join(here, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, "entry.png"));
const bytes = statSync(join(outDir, "entry.png")).size;
if (bytes > 1048576) {
  console.error(`entry.png is ${bytes} bytes, over the 1 MiB gate cap`);
  process.exit(1);
}
console.log(`copied entry.png (${bytes} bytes) to ${outDir}`);

// Entry point for the make.fun news-image-20261204 entry.
//
// The image itself is drawn by generate.py (Pillow) and shipped in this
// repository as entry.png. This program only copies that file into the
// output directory the grader provides, so the run is fully deterministic:
// the same bytes go out every time, with no network and no other input.
import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });

// entry.png sits next to this file in the repository, so the copy works
// wherever the grader mounts the repo.
const source = new URL("./entry.png", import.meta.url);
copyFileSync(source, join(outDir, "entry.png"));

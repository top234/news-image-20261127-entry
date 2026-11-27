import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Entry program: render entry.png with generate.py (PIL), fall back to the
// bundled entry.png if Python/PIL/rendering fails. Verifies the PNG before
// and after writing it to the output directory.
const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.OUTPUT_DIR ?? process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const outPath = join(outDir, "entry.png");
const bundled = join(here, "entry.png");
const script = join(here, "generate.py");

function sha256(buf: Buffer): string {
  return createHash("sha256").update(buf).digest("hex");
}

function verifyPng(buf: Buffer, label: string): void {
  const sig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (buf.length < 8 || !buf.subarray(0, 8).equals(sig)) throw new Error(`${label}: bad PNG signature`);
  if (buf.length < 33 || buf.toString("ascii", 12, 16) !== "IHDR") throw new Error(`${label}: missing IHDR`);
  const w = buf.readUInt32BE(16);
  const h = buf.readUInt32BE(20);
  if (w !== 1024 || h !== 1024) throw new Error(`${label}: expected 1024x1024, got ${w}x${h}`);
  if (buf.length > 1048576) throw new Error(`${label}: ${buf.length} bytes exceeds 1 MiB`);
  if (!buf.subarray(buf.length - 12).equals(Buffer.concat([Buffer.from([0, 0, 0, 0]), Buffer.from("IEND"), Buffer.from([0xae, 0x42, 0x60, 0x82])]))) {
    throw new Error(`${label}: missing IEND trailer`);
  }
}

function renderWithPython(tmpPath: string): boolean {
  for (const py of ["python3", "python"]) {
    const r = spawnSync(py, [script, tmpPath], { encoding: "utf8" });
    if (r.status === 0 && existsSync(tmpPath)) return true;
    console.error(`render via ${py} failed (status ${r.status}): ${(r.stderr || "").trim().slice(0, 300)}`);
  }
  return false;
}

mkdirSync(outDir, { recursive: true });
const tmpPath = join(outDir, ".entry-render.png");
let mode = "rendered";
let ok = false;
if (existsSync(script)) ok = renderWithPython(tmpPath);
if (!ok) {
  mode = "bundled-fallback";
  copyFileSync(bundled, tmpPath);
}
const buf = readFileSync(tmpPath);
verifyPng(buf, mode);
writeFileSync(outPath, buf);
const finalBuf = readFileSync(outPath);
verifyPng(finalBuf, "output");
// Temp render file is scratch only: remove it so the output dir holds just entry.png.
try { rmSync(tmpPath); } catch { /* already gone; entry.png is what matters */ }
console.log(`entry.png ${finalBuf.length} bytes sha256=${sha256(finalBuf)} mode=${mode}`);

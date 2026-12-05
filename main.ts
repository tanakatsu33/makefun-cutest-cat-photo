import { existsSync, mkdirSync, readFileSync, copyFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;
const MAX_BYTES = 1024 * 1024; // 1 MiB
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function scriptDir(): string {
  if (typeof __dirname !== "undefined") return __dirname;
  return dirname(fileURLToPath(import.meta.url));
}

function validatePng(path: string): void {
  if (!existsSync(path)) {
    throw new Error(`entry.png not found at ${path}`);
  }

  const stats = statSync(path);
  if (!stats.isFile()) {
    throw new Error(`entry.png at ${path} is not a regular file`);
  }

  const size = stats.size;
  if (size > MAX_BYTES) {
    throw new Error(`entry.png is ${size} bytes; must be at most ${MAX_BYTES} bytes (1 MiB)`);
  }

  const data = readFileSync(path);
  if (data.length < 24 || !data.subarray(0, 8).equals(PNG_SIGNATURE)) {
    throw new Error("entry.png is not a valid PNG file (bad signature)");
  }
  if (data.readUInt32BE(8) !== 13 || data.toString("ascii", 12, 16) !== "IHDR") {
    throw new Error("entry.png is not a valid PNG file (missing or malformed IHDR chunk)");
  }

  const width = data.readUInt32BE(16);
  const height = data.readUInt32BE(20);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    throw new Error(
      `entry.png is ${width}x${height}; must be ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`,
    );
  }
}

function main(): void {
  const source = join(scriptDir(), "entry.png");
  validatePng(source);

  const outputDir = resolve(process.env.MAKEFUN_OUTPUT_DIR || "/output");
  mkdirSync(outputDir, { recursive: true });

  const destination = join(outputDir, "entry.png");
  copyFileSync(source, destination);
  console.log(`Copied ${source} -> ${destination}`);
}

main();

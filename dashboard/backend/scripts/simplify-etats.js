#!/usr/bin/env node
/**
 * Read the original alarms CSV exported from the IHM and produce a copy
 * where the 4 raw "Etat" values are collapsed to the 2 business states
 * the management dashboard actually uses:
 *
 *   "+"                       -> ALARME   (fault appeared)
 *   "Verrouillage"            -> ALARME   (interlock = same fault, worst case)
 *   "-"                       -> NORMAL   (fault cleared)
 *   "Acquittement - Système"  -> NORMAL   (operator acknowledged / handled)
 *
 * Output keeps EXACTLY the same format as the source so the IHM can swap
 * files transparently:
 *   - UTF-16 LE encoding with BOM
 *   - CRLF line terminators
 *   - ';' field separator with '"..."' quoted fields when needed
 *   - same 6 columns in the same order
 *
 * Usage:
 *   node scripts/simplify-etats.js [inputCsv] [outputCsv]
 * Defaults:
 *   input  = ../FP_05_05_26.csv  (repo root)
 *   output = ./data/alarms_simplified.csv
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..", "..", "..");

const inputArg = process.argv[2];
const outputArg = process.argv[3];

const INPUT =
  inputArg ||
  (fs.existsSync(path.join(ROOT, "FP_05_05_26.csv"))
    ? path.join(ROOT, "FP_05_05_26.csv")
    : path.join(__dirname, "..", "data", "alarms.csv"));

const OUTPUT = outputArg || path.join(__dirname, "..", "data", "alarms_simplified.csv");
const OUTPUT_ROOT_COPY = path.join(ROOT, "FP_05_05_26_simplified.csv");

const MAP = {
  "+": "ALARME",
  "-": "NORMAL",
  Verrouillage: "ALARME",
  "Acquittement - Système": "NORMAL",
};

function readUtf16(absPath) {
  const buf = fs.readFileSync(absPath);
  if (buf.length >= 2 && buf[0] === 0xff && buf[1] === 0xfe) {
    return buf.slice(2).toString("utf16le");
  }
  if (buf.length >= 2 && buf[0] === 0xfe && buf[1] === 0xff) {
    const swapped = Buffer.alloc(buf.length - 2);
    for (let i = 2; i < buf.length; i += 2) {
      swapped[i - 2] = buf[i + 1];
      swapped[i - 1] = buf[i];
    }
    return swapped.toString("utf16le");
  }
  return buf.toString("utf8");
}

function writeUtf16Bom(absPath, text) {
  const body = Buffer.from(text, "utf16le");
  const bom = Buffer.from([0xff, 0xfe]);
  fs.writeFileSync(absPath, Buffer.concat([bom, body]));
}

function splitCsvLine(line) {
  const out = [];
  let cur = "";
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const c = line[i];
    if (c === '"') {
      if (inQuotes && line[i + 1] === '"') {
        cur += '"';
        i++;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (c === ";" && !inQuotes) {
      out.push(cur);
      cur = "";
    } else {
      cur += c;
    }
  }
  out.push(cur);
  return out;
}

function csvEscape(value) {
  // re-quote a field if it contains ';' or '"' or starts/ends with whitespace
  const v = value ?? "";
  if (v.includes(";") || v.includes('"') || /^\s|\s$/.test(v)) {
    return `"${v.replace(/"/g, '""')}"`;
  }
  return v;
}

function transform(inputAbs, outputAbs) {
  const text = readUtf16(inputAbs);
  const lines = text.split(/\r?\n/);
  const outLines = [];
  const stats = { kept: 0, mapped: { ALARME: 0, NORMAL: 0 }, skipped: 0, unknown: {} };

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line.length === 0) continue;

    // Keep the header row untouched.
    if (i === 0) {
      outLines.push(line);
      continue;
    }

    const cols = splitCsvLine(line);
    if (cols.length < 6) {
      // pass through unparseable rows verbatim so we never lose data
      outLines.push(line);
      continue;
    }

    const rawEtat = cols[0].trim();
    let newEtat;
    if (rawEtat in MAP) {
      newEtat = MAP[rawEtat];
    } else if (/^acquittement/i.test(rawEtat)) {
      newEtat = "NORMAL";
    } else if (/^verrouillage/i.test(rawEtat)) {
      newEtat = "ALARME";
    } else if (rawEtat === "" || rawEtat === "?") {
      stats.skipped++;
      continue; // drop header-junk / empty rows
    } else {
      stats.unknown[rawEtat] = (stats.unknown[rawEtat] || 0) + 1;
      // fall back to whichever side makes most sense: keep raw
      newEtat = rawEtat;
    }

    cols[0] = newEtat;
    stats.kept++;
    if (newEtat === "ALARME" || newEtat === "NORMAL") stats.mapped[newEtat]++;

    outLines.push(cols.map(csvEscape).join(";"));
  }

  const outText = outLines.join("\r\n") + "\r\n";
  fs.mkdirSync(path.dirname(outputAbs), { recursive: true });
  writeUtf16Bom(outputAbs, outText);
  return stats;
}

function main() {
  if (!fs.existsSync(INPUT)) {
    console.error(`[simplify] input file not found: ${INPUT}`);
    process.exit(1);
  }
  console.log(`[simplify] input : ${INPUT}`);
  console.log(`[simplify] output: ${OUTPUT}`);
  const stats = transform(INPUT, OUTPUT);

  // Also drop a copy next to the original CSV for the IHM team.
  try {
    fs.copyFileSync(OUTPUT, OUTPUT_ROOT_COPY);
    console.log(`[simplify] copy  : ${OUTPUT_ROOT_COPY}`);
  } catch (e) {
    console.warn(`[simplify] could not write root copy: ${e.message}`);
  }

  console.log(`[simplify] kept   : ${stats.kept} rows`);
  console.log(`[simplify] ALARME : ${stats.mapped.ALARME}`);
  console.log(`[simplify] NORMAL : ${stats.mapped.NORMAL}`);
  console.log(`[simplify] skipped: ${stats.skipped} rows`);
  if (Object.keys(stats.unknown).length) {
    console.log(`[simplify] unknown etats kept as-is:`, stats.unknown);
  }
}

main();

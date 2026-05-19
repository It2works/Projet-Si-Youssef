import fs from "node:fs";

// Zone codes -> human readable areas of the furnace plant.
export const ZONE_LABELS = {
  SID: "Centrale hydraulique",
  SST: "Sous-station électrique",
  ADD: "Additions / Silos ferro-alliages",
  GEN: "Général four-poche",
  FUM: "Extraction fumées",
  REL: "Refroidissement électrodes",
  RAF: "Refroidissement voûte",
  TRF: "Cabine transformateur",
  COM: "Communication",
};

// Etat codes used in the source file.
// The IHM can produce two flavours of export:
//   1) Original  (4 states): "+", "-", "Verrouillage", "Acquittement - Système"
//   2) Simplified (2 states): "ALARME", "NORMAL"   <- post-business-rule export
// We normalize both into the same internal vocabulary so the dashboard runs
// unchanged whichever file is fed to it.
//   +    => fault appeared    (counts toward "Apparitions" / ALARME bucket)
//   -    => fault cleared     (counts toward "Disparitions" / NORMAL bucket)
//   LOCK => interlock         (sub-type of ALARME, only present in original)
//   ACK  => operator ack      (sub-type of NORMAL, only present in original)
// Only the 2 business-relevant states are exposed to the dashboard.
// Internally LOCK/ACK still exist for backward compatibility with the
// original CSV, but they are merged into +/- before reaching the UI.
export const STATE_LABELS = {
  "+": "ALARME",
  "-": "NORMAL",
};

// All raw IHM états collapse to the same 2-state business model:
//   ALARME  ('+') = something is wrong on the plant
//   NORMAL  ('-') = situation back to nominal / handled
// This holds whether we read the original 4-état file or the simplified one.
function normalizeState(raw) {
  const v = (raw || "").trim();
  if (v === "+") return "+";
  if (v === "-") return "-";
  if (/^acquittement/i.test(v)) return "-"; // operator ack -> NORMAL
  if (/^verrouillage/i.test(v)) return "+"; // interlock fired -> ALARME
  if (/^alarme$/i.test(v)) return "+";
  if (/^normal$/i.test(v)) return "-";
  return v || "?";
}

// "DD/MM/YY" -> ISO "YYYY-MM-DD"  (assume 20YY)
function parseDate(d) {
  if (!d) return null;
  const m = d.trim().match(/^(\d{2})\/(\d{2})\/(\d{2})$/);
  if (!m) return null;
  const [, dd, mm, yy] = m;
  const year = 2000 + Number(yy);
  return `${year}-${mm}-${dd}`;
}

// "HH.MM.SS AM/PM" -> 24h "HH:MM:SS" + hour number
function parseTime(t) {
  if (!t) return { time: null, hour: null };
  const m = t.trim().match(/^(\d{1,2})\.(\d{2})\.(\d{2})\s*(AM|PM)?$/i);
  if (!m) return { time: null, hour: null };
  let h = Number(m[1]);
  const mm = m[2];
  const ss = m[3];
  const ap = (m[4] || "").toUpperCase();
  if (ap === "PM" && h < 12) h += 12;
  if (ap === "AM" && h === 12) h = 0;
  return {
    time: `${String(h).padStart(2, "0")}:${mm}:${ss}`,
    hour: h,
  };
}

// "HH.MM.SS" (hours can overflow, e.g. "139.49.33") -> seconds
function parseDuration(d) {
  if (!d) return 0;
  const m = d.trim().match(/^(\d+)\.(\d{2})\.(\d{2})$/);
  if (!m) return 0;
  return Number(m[1]) * 3600 + Number(m[2]) * 60 + Number(m[3]);
}

// Pull alarm id and short label out of e.g. "[17] :   Alarme Minimum Nivel Res.-Aire Cent.Hydraulique"
function parseAlarmText(text) {
  if (!text) return { code: null, message: "" };
  const t = text.trim();
  const m = t.match(/^\[\s*(\d+)\s*\]\s*:?\s*(.*)$/);
  if (m) return { code: Number(m[1]), message: m[2].trim() };
  return { code: null, message: t };
}

// Split a CSV line using the given separator. Supports '"..."' quoted fields.
function splitCsvLine(line, sep = ";") {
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
    } else if (c === sep && !inQuotes) {
      out.push(cur);
      cur = "";
    } else {
      cur += c;
    }
  }
  out.push(cur);
  return out.map((s) => s.trim());
}

// Pick ';' or ',' by counting occurrences in a non-quoted scan of the header.
function detectSeparator(headerLine) {
  let semi = 0;
  let comma = 0;
  let inQuotes = false;
  for (let i = 0; i < headerLine.length; i++) {
    const c = headerLine[i];
    if (c === '"') inQuotes = !inQuotes;
    else if (!inQuotes) {
      if (c === ";") semi++;
      else if (c === ",") comma++;
    }
  }
  return semi >= comma ? ";" : ",";
}

export function loadAlarmsCsv(absPath) {
  // Source files can come in several flavours:
  //   - IHM original :   UTF-16 LE with BOM, CRLF, ';' separator
  //   - Re-saved by IDE: UTF-8  with BOM, LF,   ',' or ';' separator
  // We auto-detect both the encoding and the delimiter.
  const buf = fs.readFileSync(absPath);
  let text;
  if (buf.length >= 2 && buf[0] === 0xff && buf[1] === 0xfe) {
    text = buf.slice(2).toString("utf16le");
  } else if (buf.length >= 2 && buf[0] === 0xfe && buf[1] === 0xff) {
    const swapped = Buffer.alloc(buf.length - 2);
    for (let i = 2; i < buf.length; i += 2) {
      swapped[i - 2] = buf[i + 1];
      swapped[i - 1] = buf[i];
    }
    text = swapped.toString("utf16le");
  } else if (buf.length >= 3 && buf[0] === 0xef && buf[1] === 0xbb && buf[2] === 0xbf) {
    text = buf.slice(3).toString("utf8");
  } else {
    text = buf.toString("utf8");
  }
  // Strip any stray BOM character that survived the decode.
  if (text.charCodeAt(0) === 0xfeff) text = text.slice(1);

  const lines = text.split(/\r?\n/).filter((l) => l.length > 0);
  if (lines.length === 0) return [];

  const sep = detectSeparator(lines[0]);

  const rows = [];
  for (let i = 1; i < lines.length; i++) {
    const cols = splitCsvLine(lines[i], sep);
    if (cols.length < 6) continue;
    const [etatRaw, dateRaw, timeRaw, durRaw, zoneRaw, textRaw] = cols;
    const date = parseDate(dateRaw);
    if (!date || date.startsWith("1999")) continue; // skip the bogus 30/12/99 header-ish row
    const { time, hour } = parseTime(timeRaw);
    const durationSec = parseDuration(durRaw);
    const { code, message } = parseAlarmText(textRaw);
    const state = normalizeState(etatRaw);
    if (!["+", "-"].includes(state)) continue;
    const zone = (zoneRaw || "").trim().toUpperCase();
    if (!zone) continue;
    const timestamp = time ? new Date(`${date}T${time}`) : new Date(date);
    rows.push({
      id: rows.length + 1,
      state,
      stateLabel: STATE_LABELS[state] || state,
      date,
      time,
      hour,
      timestamp: timestamp.toISOString(),
      durationSec,
      zone,
      zoneLabel: ZONE_LABELS[zone] || zone || "Inconnu",
      code,
      message,
      raw: textRaw,
    });
  }
  return rows;
}

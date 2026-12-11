// RNF-10: CI fails if a translation key is missing in pt-BR or en-US, or a value is empty.
import { readFileSync } from "node:fs";

const LOCALES = ["en-US", "pt-BR"];

function flatten(obj, prefix = "") {
  return Object.entries(obj).flatMap(([key, value]) => {
    const path = prefix ? `${prefix}.${key}` : key;
    return value !== null && typeof value === "object" ? flatten(value, path) : [[path, value]];
  });
}

const maps = Object.fromEntries(
  LOCALES.map((l) => [l, new Map(flatten(JSON.parse(readFileSync(new URL(`../src/i18n/${l}.json`, import.meta.url), "utf8"))))]),
);

const problems = [];
const allKeys = new Set(LOCALES.flatMap((l) => [...maps[l].keys()]));
for (const key of [...allKeys].sort()) {
  for (const l of LOCALES) {
    const value = maps[l].get(key);
    if (value === undefined) problems.push(`missing in ${l}: ${key}`);
    else if (typeof value !== "string" || value.trim() === "") problems.push(`empty in ${l}: ${key}`);
  }
}

if (problems.length > 0) {
  console.error(`i18n check failed (${problems.length}):\n  ${problems.join("\n  ")}`);
  process.exit(1);
}
console.log(`i18n check passed: ${allKeys.size} keys in ${LOCALES.join(", ")}.`);

// Automated tests for Wave 1 apps. Extracts each app's embedded core logic
// from its HTML file and exercises it in Node (no browser needed). MIT.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const ROOT = dirname(dirname(fileURLToPath(import.meta.url)));
const files = readdirSync(join(ROOT, "apps")).filter(f => f.endsWith(".html")).sort();
let pass = 0, fail = 0; const failures = [], rows = [];
const check = (app, name, cond) => { if (cond) pass++; else { fail++; failures.push(`${app}: ${name}`); } };

for (const file of files) {
  const html = readFileSync(join(ROOT, "apps", file), "utf8");
  const app = file;
  // Static / accessibility / offline checks
  check(app, "doctype+lang", html.startsWith("<!DOCTYPE html>") && html.includes('lang="en"'));
  check(app, "viewport", html.includes("width=device-width"));
  check(app, "aria labels", (html.match(/aria-label/g) || []).length >= 3);
  check(app, "skip link", html.includes('class="skip"'));
  check(app, "no CDN/external assets", !/(src|href)="https?:\/\//.test(html));
  check(app, "no personal data markers", !new RegExp(["osc"+"ar","fauv"+"arque","m1000"+"coder"].join("|"),"i").test(html));
  check(app, "size 8-80KB", html.length > 8000 && html.length < 80000);

  const cfgMatch = html.match(/window\.APP_CONFIG=(\{.*?\});<\/script>/s);
  const coreMatch = html.match(/<script id="app-core">([\s\S]*?)<\/script>/);
  check(app, "config+core embedded", !!cfgMatch && !!coreMatch);
  if (!cfgMatch || !coreMatch) { rows.push([file, "FAIL extract"]); continue; }
  const cfg = JSON.parse(cfgMatch[1]);
  const sandbox = { console, crypto: globalThis.crypto, btoa, atob, TextEncoder, TextDecoder, setInterval, clearInterval };
  sandbox.module = { exports: {} }; sandbox.window = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(coreMatch[1], sandbox);
  const Core = sandbox.module.exports;
  let checksBefore = pass + fail, failBefore = fail;

  if (cfg.special === "vault") {
    const blob = await Core.encryptJSON("correct horse battery", { entries: [{ title: "x", secret: "s3cret" }] });
    check(app, "vault ciphertext hides secret", !JSON.stringify(blob).includes("s3cret"));
    const back = await Core.decryptJSON("correct horse battery", blob);
    check(app, "vault round-trip", back.entries[0].secret === "s3cret");
    let rejected = false; try { await Core.decryptJSON("wrong password", blob); } catch { rejected = true; }
    check(app, "vault wrong password rejected", rejected);
    const pw = Core.generate(20);
    check(app, "generator length+strength", pw.length === 20 && Core.strength(pw).bits > 80);
    check(app, "weak password flagged", Core.strength("sunshine1").label === "weak");
  } else {
    const mem = {}; const storage = { getItem: k => mem[k] ?? null, setItem: (k, v) => { mem[k] = v; } };
    const store = Core.createStore(cfg, storage);
    const items = store.load();
    check(app, "demo seeded", items.length === cfg.demo.length && items.length >= 5);
    check(app, "demo categories valid", items.every(i => cfg.cats.includes(i.cat)));
    check(app, "validation rejects empty title", !store.add({ title: "", cat: cfg.cats[0], value: 1 }).ok);
    const added = store.add({ title: "Test item ZZ", cat: cfg.cats[0], value: 10, value2: 2, date: "2030-01-01", status: cfg.statuses[0], note: "t" });
    check(app, "add works", added.ok && store.items[0].title === "Test item ZZ");
    check(app, "persistence written", (mem[store.key] || "").includes("Test item ZZ"));
    const store2 = Core.createStore(cfg, storage); store2.load();
    check(app, "persistence reload", store2.items.some(i => i.title === "Test item ZZ"));
    check(app, "update works", store.update(added.item.id, { value: 5 }).ok &&
      store.items.find(i => i.id === added.item.id).value === 5);
    check(app, "toggle works", store.toggle(added.item.id) === true);
    check(app, "duplicate works", !!store.duplicate(added.item.id));
    const found = Core.filterItems(store.items, "test item zz", "All", "All");
    check(app, "search finds item", found.length >= 1);
    check(app, "category filter", Core.filterItems(store.items, "", cfg.cats[0], "All").every(i => i.cat === cfg.cats[0]));
    check(app, "sort by value desc", (() => { const s = Core.sortItems(store.items, "value-desc");
      return s.every((v, i) => i === 0 || s[i - 1].value >= v.value); })());
    const st = Core.stats(cfg, store.items);
    check(app, "stats computed", st.count === store.items.length && typeof st.custom === "string" && st.custom.length > 0);
    check(app, "chart data", Core.chartData(cfg, store.items).length >= 1);
    // Studio tool with its default inputs (weather defaults to offline manual mode)
    const vals = {}; cfg.tool.inputs.forEach(i => vals[i.id] = i.value);
    let out = Core.runTool(cfg, vals); if (out && out.then) out = await out;
    check(app, "studio tool returns result", typeof out === "string" && out.length > 15 && !/NaN|undefined/.test(out));
    const exported = store.exportJSON();
    check(app, "export JSON valid", JSON.parse(exported).items.length === store.items.length);
    const n = store.items.length;
    store.remove(added.item.id);
    check(app, "delete works", store.items.length === n - 1);
    check(app, "undo restores", store.undo() && store.items.length === n);
    check(app, "import rejects garbage", !store.importJSON("{oops").ok);
    check(app, "import round-trip", store.importJSON(exported).ok && store.items.length === n);
    check(app, "reset restores demo", store.reset().length === cfg.demo.length);
  }
  rows.push([file, fail === failBefore ? `PASS (${pass + fail - checksBefore} checks)` : "FAIL"]);
}

// Catalogue checks
const index = readFileSync(join(ROOT, "index.html"), "utf8");
check("index", "catalogue lists all apps", files.every(f => index.includes("apps/" + f)));
check("index", "catalogue searchable", index.includes('id="q"') && index.includes('id="fam"'));
const manifest = JSON.parse(readFileSync(join(ROOT, "manifest.json"), "utf8"));
check("manifest", "count matches files", manifest.count === files.length);

const report = `# Wave 1 — Test report

Generated by \`node tools/test_apps.mjs\` on ${new Date().toISOString().slice(0, 10)}.

- Apps tested: **${files.length}**
- Checks passed: **${pass}** · failed: **${fail}**
- Method: each app's embedded core logic is extracted from its HTML and run in Node —
  demo seeding, validation, CRUD, duplicate/toggle, undo, persistence round-trip,
  search/filter/sort, stats, chart data, Studio-tool formula with default inputs,
  JSON export/import, plus static checks (offline/no-CDN, ARIA, viewport, anonymisation).
  The password vault is tested with real WebCrypto (encrypt/decrypt, wrong-password
  rejection, generator, strength). Weather is tested in offline manual mode;
  live Open-Meteo mode needs internet and is not exercised here.
- Not covered: real-browser rendering/screenshots (no headless browser available in the
  build environment) — open \`index.html\` / \`contact-sheet.svg\` to judge visuals.

| App file | Result |
|---|---|
${rows.map(r => `| ${r[0]} | ${r[1]} |`).join("\n")}
${failures.length ? "\n## Failures\n\n" + failures.map(f => "- " + f).join("\n") + "\n" : "\nAll checks passed.\n"}`;
writeFileSync(join(ROOT, "TEST_REPORT.md"), report);
console.log(`apps=${files.length} pass=${pass} fail=${fail}`);
failures.forEach(f => console.log("FAIL", f));
process.exit(fail ? 1 : 0);

// Local-only regression check for UnrealFabAssistant bb43369.
// node check.cjs /path/to/UnrealFabAssistant (Playwright 1.60.0, Chromium)
const { chromium } = require("playwright");
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const { createHash } = require("node:crypto");

function source(name, expected) {
  const bytes = fs.readFileSync(path.resolve(process.argv[2], name));
  assert.equal(createHash("sha256").update(bytes).digest("hex"), expected, name);
  return bytes.toString("utf8");
}
const panel = source("tampermonkey.js", "493dba538f5f3e415c8a3857a86fb745461c9a5ee19aa283ceda1f99a8e82f69");
const engine = source("run.js", "ecb1acb3e97f891dfba4a2b35841547ee707dd300d17c9a77858bf55f5620b63");

async function check(browser, scenario) {
  const context = await browser.newContext({
    offline: true, serviceWorkers: "block", deviceScaleFactor: 2,
    viewport: { width: 620, height: 400 }
  });
  const page = await context.newPage();
  const violations = [];
  // Simulate an origin on an empty page. No request ever passes through.
  await context.route("**/*", route => {
    const req = route.request();
    if (req.isNavigationRequest() && req.url() === "https://www.fab.com/") {
      return route.fulfill({contentType: "text/html", body: "<!doctype html><body></body>"});
    }
    violations.push(req.url());
    return route.abort();
  });
  await page.goto("https://www.fab.com/");
  await page.evaluate(({ scenario, engine }) => {
    document.cookie = "fab_csrftoken=offline_fixture";
    const audit = window.audit = { pages: [], details: [], attempts: [], closed: false };
    const quixel = scenario === "seller";
    const fourPages = ["regular", "seller"].includes(scenario);
    const catalog = fourPages ? [["owned1"], ["owned2"], ["owned3"], ["roof"]] :
       scenario === "close" ? [["roof"]] : [["owned1", "paid", "roof", "unknown", "status200"]];
    const response = data => new Response(JSON.stringify(data), {status: 200});
    // Mock the fetch API in memory, including the userscript's loader.
    window.fetch = async (address, init = {}) => {
      const url = new URL(address);
      if (url.hostname === "raw.githubusercontent.com" && url.pathname.endsWith("/main/run.js")) {
        return new Response(engine);
      }
      if (url.pathname.endsWith("/search")) {
        const inScope = quixel ? url.searchParams.get("seller") === "Quixel Megascans"
                               : url.searchParams.get("channels") === "unreal-engine";
        if (!inScope) return response({ results: [], cursors: {} });
        const cursor = url.searchParams.get("cursor");
        const i = cursor === "null" ? 0 : Number(cursor);
        audit.pages.push(i + 1);
        if (scenario === "close" && i === 0) {
          document.querySelector("#tm-console-viewer button").click();
          audit.closed = !document.getElementById("tm-console-viewer");
        }
        return response({ results: catalog[i].map(uid => ({uid})),
          cursors: {next: i + 1 < catalog.length ? String(i+1) : null} });
      }
      if (url.pathname.endsWith("/listings-states")) {
        return response(url.searchParams.getAll("listing_ids").filter(id => id !== "unknown")
          .map(uid => ({uid, acquired: uid.startsWith("owned")})));
      }
      const parts = url.pathname.split("/");
      if (parts.at(-1) === "add-to-library") {
        const uid = parts.at(-2);
        const status = uid === "status200" ? 200 : 204;
        audit.attempts.push({uid, offer: init.body.get("offer_id"), status,
                             afterClose: audit.closed});
        return new Response(null, {status});
      }
      const uid = parts.at(-1);
      audit.details.push(uid);
      const price = uid === "paid" ? 15 : 0;
      const licenses = ["professional", "personal"].map(slug => ({
        slug, priceTier: { price }, offerId: slug + "-" + uid
      }));
      return response({title: "Fixture: " + uid, licenses});
    };
    document.addEventListener("unreal-fab-assistant-progress", e => {
      if (e.detail.finished) audit.total = e.detail.totalCount;
    }, true);
  }, {scenario, engine});
  await page.addScriptTag({content: panel});
  const ui = page.locator("#tm-console-viewer");
  if (scenario === "regular") await ui.screenshot({path:"panel.png"});
  await page.getByRole("button", { name: scenario === "seller" ? "Add Quixel Megascans" : "Start work" }).click();
  await page.waitForFunction(() => "total" in window.audit, undefined, {timeout: 15000});
  if (scenario === "regular" || scenario === "seller") await ui.screenshot({path:scenario+".png"});
  const result = await page.evaluate(() => window.audit);
  await context.close();
  assert.deepEqual(violations, []);
  assert.equal(result.total, scenario === "regular" ? 0 : 1);
  assert.deepEqual(result.pages, scenario === "regular" ? [1,2,3] :
                   scenario === "seller" ? [1,2,3,4] : [1]);
  if (scenario !== "regular") {
    assert.ok(result.attempts.some(x => x.uid === "roof" && x.offer === "professional-roof"
      && x.status === 204 && x.afterClose === (scenario === "close")));
  }
  if (scenario === "offers") {
    assert.deepEqual([...result.details].sort(), ["paid","roof","status200"]);
    assert.deepEqual(result.attempts.map(x => x.uid).sort(), ["roof","status200"]);
  }
  return result;
}
(async () => {
  const browser = await chromium.launch({args:["--host-resolver-rules=MAP * ~NOTFOUND"]});
  try {
    const report = {fixture: "Offline only; no Fab account, purchases or downloads", cases: {}};
    for (const id of ["regular", "seller", "offers", "close"]) {
      report.cases[id] = await check(browser, id);
    }
    console.log(JSON.stringify(report,null,2));
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });

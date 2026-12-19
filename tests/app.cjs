const { chromium } = require("playwright-core"),
  fs = require("fs"),
  assert = require("node:assert/strict");
const root = process.env.PAGES_URL || "https://mir.test/proyecto/";
const key = "simulacro-mir-2027:v1";
const items = JSON.parse(fs.readFileSync("data/banco.json"));
(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM,
    args: ["--no-sandbox"],
  });
  try {
    const page = await browser.newPage({
      viewport: { width: 375, height: 815 },
    });
    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));
    page.setDefaultTimeout(process.env.PAGES_URL ? 20000 : 5000);
    if (!process.env.PAGES_URL)
      await page.route(root + "**", (route) => {
        let path =
          new URL(route.request().url()).pathname.slice("/proyecto/".length) ||
          "index.html";
        if (path === "data/banco.json") return route.fulfill({ json: items });
        return route.fulfill({ path });
      });
    const sel = (a) => '[data-action="' + a + '"]';
    const click = (a) => page.locator(sel(a)).first().click();
    const saved = () =>
      page.evaluate((k) => JSON.parse(localStorage.getItem(k)), key);
    const resize = async (w) => {
      await page.setViewportSize({ width: w, height: 820 });
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        "Ancho " + w,
      );
    };
    await page.goto(root);
    await page.waitForSelector(sel("practice"));
    await resize(1280);
    await resize(375);
    await click("practice");
    await resize(320);
    await resize(390);
    assert.deepEqual(
      await page.evaluate(() => [...bank].sort((a, b) => a.id - b.id)),
      items,
    );
    const order = await page.evaluate(() => bank.map((q) => q.id));
    assert.equal(new Set(order).size, 210);
    assert.deepEqual(
      order.slice(200),
      [201, 202, 203, 204, 205, 206, 207, 208, 209, 210],
    );
    const expected = items[order[0] - 1];
    await click("answer-" + expected.correcta);
    await click("check");
    assert.equal(
      await page.locator(".feedback a").getAttribute("href"),
      expected.url,
    );
    assert.equal(await page.locator(".correct").count(), 1);
    assert.equal(await page.locator(".option:disabled").count(), 4);
    await click("flag");
    await click("next");
    await page.keyboard.press("2");
    assert.equal((await saved()).answers[1], 1);
    await click("clear");
    await click("map");
    await click("map-flag");
    assert.equal(await page.locator(".grid button").count(), 1);
    await click("go-0");
    await page.reload();
    await click("resume");
    assert.equal(await page.locator(".feedback").count(), 1);
    await click("home");
    await click("exam");
    await click("close");
    assert.equal((await saved()).mode, "practice");
    await click("exam");
    await click("start-exam");
    assert.equal(await page.locator("time").count(), 1);
    await click("answer-" + expected.correcta);
    await click("next");
    await click("answer-" + ((items[order[1] - 1].correcta + 1) % 4));
    await click("map");
    await click("map-reserve");
    assert.equal(await page.locator(".grid button").count(), 10);
    await click("go-209");
    await click("answer-" + items[209].correcta);
    assert.equal(await page.locator(".feedback,.correct,.wrong").count(), 0);
    await click("finish");
    await click("close");
    await click("finish");
    await click("submit");
    assert.deepEqual(await page.locator(".stats strong").allTextContents(), [
      "1",
      "1",
      "198",
      "2",
    ]);
    await page.locator(".areas summary").click();
    await resize(320);
    const totals = await page.locator(".areas tbody tr").evaluateAll(rows =>
      rows.reduce((a,row) => a.map((n,i) => n + Number(row.cells[i+1].textContent)),[0,0,0]));
    assert.deepEqual(totals,[1,1,198]);
    const area = await page.locator(".areas button").first().textContent();
    await page.locator(".areas button").first().click();
    assert(await page.evaluate(a => indices().every(i => i < 200 && bank[i].area === a),area));
    await click("results");
    await click("review-wrong");
    assert.equal(await page.locator(".wrong").count(), 1);
    await click("results");
    await click("review-blank");
    assert.equal(await page.locator(".feedback h3").textContent(), "En blanco");
    await click("results");
    await click("home");
    await click("exam");
    await click("start-exam");
    await page.evaluate((k) => {
      const s = JSON.parse(localStorage.getItem(k));
      s.deadline = Date.now() - 1;
      localStorage.setItem(k, JSON.stringify(s));
    }, key);
    await page.reload();
    await page.waitForSelector(".stats");
    assert.equal((await saved()).expired, true);
    const checks = await page.evaluate(() => {
      state.answers = bank.map((q) => q.correcta);
      const failures = [];
      for (let i = 0; i < 210; i++) {
        state.i = i;
        screen = "question";
        filter = "all";
        render(false);
        if (
          document.querySelectorAll(".option").length !== 4 ||
          !document
            .querySelector(".correct")
            ?.textContent.includes(bank[i].opciones[bank[i].correcta]) ||
          document.querySelector(".feedback a").getAttribute("href") !==
            bank[i].url ||
          document.documentElement.scrollWidth > innerWidth
        )
          failures.push(i + 1);
      }
      return [score(0, 200), failures];
    });
    assert.deepEqual(checks, [
      { hits: 200, errors: 0, blanks: 0, points: 600 },
      [],
    ]);
    assert(!errors.length, errors.join(";"));
    console.log(
      "OK · práctica, reloj, mapa, borrado, persistencia, reservas, netas, filtros, caducidad y 210 correcciones.",
    );
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});

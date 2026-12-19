const { chromium } = require("playwright-core"),
  fs = require("fs"),
  assert = require("assert");
const root = process.env.PAGES_URL || "https://mir.test/proyecto/";
(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM,
    args: ["--no-sandbox"],
  });
  try {
    const page = await browser.newPage({
      viewport: { width: 360, height: 800 },
    });
    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));
    if (!process.env.PAGES_URL)
      await page.route("https://mir.test/proyecto/**", (route) => {
        let path = new URL(route.request().url()).pathname.slice(
          "/proyecto/".length,
        );
        return route.fulfill({ path });
      });
    await page.goto(root + "estudio.html");
    await page.waitForSelector(".row");
    for (const w of [320, 390, 1280]) {
      await page.setViewportSize({ width: w, height: 820 });
      for (const source of ["ApruebaMIR", "RadarMIR"]) {
        await page.selectOption("#source", source);
        for (const period of ["0", "1"])
          for (const order of ["rise", "frequency", "fall"]) {
            await page.selectOption("#period", period);
            await page.selectOption("#order", order);
            assert(
              await page.evaluate(
                () => document.documentElement.scrollWidth <= innerWidth,
              ),
              "ancho" + w,
            );
            assert.equal(await page.locator(".row").count(), 8);
            if (order === "frequency")
              assert.equal(
                await page.locator(".row b").first().textContent(),
                "Cardiología",
              );
          }
        await page.locator("#more").click();
        assert((await page.locator(".row").count()) > 25);
        await page.locator("#more").click();
      }
    }
    assert(!errors.length, errors.join(";"));
    console.log(
      "OK · gráfico: 36 combinaciones, 3 tamaños, despliegue y contracción.",
    );
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});

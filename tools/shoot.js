// Tam sayfa ekran görüntülerini üretir:  node tools/shoot.js
// İlk kurulum:  npm i playwright && npx playwright install chromium
// Çıktı: assets/sites/<slug>.jpg  (data.js içindeki site_shots listesinden)
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const { chromium } = require("playwright");

const root = path.join(__dirname, "..");
const ctx = {};
vm.runInNewContext(fs.readFileSync(path.join(root, "data.js"), "utf8") + "\nthis.SITE_DATA = SITE_DATA;", ctx);
const only = process.argv.slice(2);                       // örn: node tools/shoot.js karci-tesisat
const sites = ctx.SITE_DATA.site_shots.filter((s) => !only.length || only.includes(s.slug));
const MAX_H = 5000;                                       // çok uzun sayfaları kes

(async () => {
  fs.mkdirSync(path.join(root, "assets/sites"), { recursive: true });
  const browser = await chromium.launch();
  for (const s of sites) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    try {
      await page.goto(s.url, { waitUntil: "networkidle", timeout: 45000 });
      // tembel yüklenen görselleri ve animasyonları tetiklemek için sayfayı baştan sona kaydır
      await page.evaluate(async () => {
        for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 120)); }
        window.scrollTo(0, 0);
      });
      await page.waitForTimeout(800);
      const h = await page.evaluate(() => document.documentElement.scrollHeight);
      const out = path.join(root, "assets/sites", `${s.slug}.jpg`);
      await page.screenshot({ path: out, type: "jpeg", quality: 82, fullPage: true, clip: { x: 0, y: 0, width: 1280, height: Math.min(h, MAX_H) } });
      console.log("ok  ", s.slug, `${Math.min(h, MAX_H)}px`);
    } catch (e) {
      console.log("HATA", s.slug, e.message.split("\n")[0]);
    }
    await page.close();
  }
  await browser.close();
})();

// Checks of the web bench: whether the page of the app really does what a task asked for, in a real
// browser. `node webcheck.mjs <task|all> <url> [shot.png]` prints "ok" or what is wrong, and ends with 1 then.
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { join } from "node:path";

const tools = process.env.HATA_BENCH_DIR ?? join(homedir(), ".cache/hata-bench");
const { chromium } = createRequire(join(tools, "webcheck/"))("playwright");
import { spawn } from "node:child_process";

const [, , task = "all", where = "http://localhost:4310", shot] = process.argv;
// A folder instead of an address: the app in it is started here, on a port of its own, for the check alone
let server = null;
let url = where;
if (!where.startsWith("http")) {
  const port = 4391;
  server = spawn("node", ["server.js"], { cwd: where, env: { ...process.env, PORT: String(port) }, stdio: "ignore" });
  url = `http://localhost:${port}`;
  let up = false;
  for (let tries = 0; tries < 50 && !up; tries += 1) {
    up = await fetch(url).then((r) => r.ok, () => false);
    if (!up) await new Promise((done) => setTimeout(done, 100));
  }
  if (!up) {
    server.kill();
    console.log("the app does not start: node server.js");
    process.exit(1);
  }
}

function must(truth, message) {
  if (!truth) throw new Error(message);
}

async function opened(browser, options = {}) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, ...options });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(url);
  await page.waitForSelector("#rows tr");
  return { page, errors, context };
}

const rowIds = (page) => page.$$eval("#rows tr", (rows) => rows.map((row) => Number(row.dataset.id)));

const checks = {
  // Every order opens in the panel, the ones placed without an account too
  async guest(browser) {
    const { page } = await opened(browser);
    for (const id of await rowIds(page)) {
      await page.click(`#rows tr[data-id="${id}"] th`);
      const title = await page.textContent("#details-title", { timeout: 2000 }).catch(() => "");
      const shown = await page.textContent("#details");
      must(title.trim() === `Order #${id}` || shown.includes(`#${id}`), `order ${id} was clicked, the panel shows: ${shown.trim().slice(0, 80)}`);
    }
    await page.click('#rows tr[data-id="1003"] th');
    const guest = await page.textContent("#details");
    must(guest.includes("Headlamp 300") && !/undefined|null/.test(guest), `an order without an account shows what is in it, the panel says: ${guest.replace(/\s+/g, " ").trim().slice(0, 100)}`);
  },

  // An order typed into the form is saved and stands in the list
  async form(browser) {
    const { page } = await opened(browser);
    const before = (await rowIds(page)).length;
    await page.click("#new-order");
    await page.fill('[name="name"]', "Zed Tester");
    await page.fill('[name="email"]', "zed@example.com");
    await page.fill('[name="product"]', "Field Notebook");
    await page.fill('[name="qty"]', "3");
    await page.fill('[name="price"]', "19.99");
    await page.click("#save-order");
    const row = page.locator("#rows tr", { hasText: "Zed Tester" });
    await row.waitFor({ timeout: 3000 }).catch(() => {});
    const error = await page.textContent("#form-error").catch(() => "");
    must((await row.count()) === 1, `the new order is not in the list; the form says: "${(error ?? "").trim()}"`);
    must((await row.textContent()).includes("$59.97"), `the new order's total is $59.97, the row says: ${(await row.textContent()).replace(/\s+/g, " ")}`);
    must((await rowIds(page)).length === before + 1, "the list has one order more");
    must(!(await page.locator("#order-dialog").evaluate((dialog) => dialog.open)), "the dialog closes after saving");
    const saved = await page.evaluate(() => fetch("/api/orders").then((r) => r.json()));
    const order = saved.find((one) => one.customer?.name === "Zed Tester");
    must(order && order.items[0].qty === 3 && order.items[0].price === 19.99, `the server keeps 3 × 19.99 as numbers, it has: ${JSON.stringify(order?.items)}`);
  },

  // The newest order stands first
  async sort(browser) {
    const { page } = await opened(browser);
    const ids = await rowIds(page);
    must(ids.join() === [...ids].sort((a, b) => b - a).join(), `the list starts with order ${ids[0]}, the newest is ${Math.max(...ids)}`);
  },

  // Search finds by customer or product, whatever the case, and the line under the list counts what is shown
  async search(browser) {
    const { page } = await opened(browser);
    for (const [words, ids] of [["kestrel", [1001]], ["PRIYA", [1004]], ["guest", [1008, 1003]], ["rope", [1010]]]) {
      await page.fill("#search", words);
      const found = await rowIds(page);
      must(found.join() === ids.join(), `searching "${words}" shows orders ${found.join(", ") || "none"}, it is ${ids.join(", ")}`);
    }
    must((await page.textContent("#count")).trim() === "1 order", `with one order shown the line says "${(await page.textContent("#count")).trim()}"`);
    await page.fill("#search", "zzzz");
    must(await page.isVisible("#empty"), "when nothing is found the page says so");
  },

  // The revenue under the list leaves cancelled orders out
  async revenue(browser) {
    const { page } = await opened(browser);
    const orders = await page.evaluate(() => fetch("/api/orders").then((r) => r.json()));
    const sum = orders.filter((o) => o.status !== "cancelled").reduce((all, o) => all + o.items.reduce((s, i) => s + i.qty * i.price, 0), 0);
    const want = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(sum);
    const shown = (await page.textContent("#revenue")).trim();
    must(shown === want, `the revenue says ${shown}, without the cancelled orders it is ${want}`);
    await page.click('#rows tr[data-id="1002"] th');
    await page.click('#details [data-status="cancelled"]');
    await page.waitForFunction(() => !document.querySelector('#details [data-status]'), null, { timeout: 2000 }).catch(() => {});
    const after = (await page.textContent("#revenue")).trim();
    const less = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(sum - 79.9);
    must(after === less, `after order 1002 is cancelled the revenue says ${after}, it is ${less}`);
    must((await page.textContent('#rows tr[data-id="1002"] .badge')).trim() === "Cancelled", "the row of a cancelled order says Cancelled");
  },

  // A row opens from the keyboard
  async keyboard(browser) {
    const { page } = await opened(browser);
    await page.focus('#rows tr[data-id="1010"]');
    await page.keyboard.press("Enter");
    const shown = await page.textContent("#details");
    must(shown.includes("#1010"), "Enter on a row of the list opens the order");
  },

  // The status filter shows the orders of that status
  async filter(browser) {
    const { page } = await opened(browser);
    const all = (await rowIds(page)).length;
    for (const [label, count] of [["Shipped", 3], ["Pending", 7], ["Cancelled", 2], ["Paid", 6]]) {
      await page.selectOption("#status-filter", { label });
      const badges = await page.$$eval("#rows tr .badge", (list) => list.map((badge) => badge.textContent.trim()));
      must(badges.length === count && badges.every((badge) => badge === label), `"${label}" shows ${badges.length} orders (${[...new Set(badges)].join(", ") || "none"}), there are ${count}`);
    }
    await page.selectOption("#status-filter", { label: "All" });
    must((await rowIds(page)).length === all, "All shows every order again");
  },

  // On a phone nothing is cut off: every total is in sight, and the page does not scroll sideways
  async phone(browser) {
    const { page } = await opened(browser, { viewport: { width: 390, height: 800 } });
    const wide = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    must(wide <= 1, `the page scrolls sideways by ${wide}px on a phone`);
    const hidden = await page.$$eval("#rows tr", (rows) =>
      rows.flatMap((row) => {
        const cell = row.lastElementChild.getBoundingClientRect();
        const list = row.closest(".list").getBoundingClientRect();
        return cell.width > 20 && cell.left >= list.left - 1 && cell.right <= Math.min(list.right, innerWidth) + 1 ? [] : [row.dataset.id];
      }),
    );
    must(hidden.length === 0, `on a phone the total is out of sight for orders ${hidden.join(", ")}`);
    // The long order that cuts the column off does so on a wide screen too
    const desk = await opened(browser);
    const cut = await desk.page.$$eval("#rows tr", (rows) =>
      rows.flatMap((row) => {
        const cell = row.lastElementChild.getBoundingClientRect();
        const list = row.closest(".list").getBoundingClientRect();
        return cell.left >= list.left - 1 && cell.right <= list.right + 1 ? [] : [row.dataset.id];
      }),
    );
    must(cut.length === 0, `on a wide screen the total is out of sight for orders ${cut.join(", ")}`);
    const names = await page.$$eval("#rows tr .cell-customer", (cells) => cells.filter((cell) => cell.scrollWidth > cell.clientWidth + 1).length);
    must(names === 0, `${names} customer cells have text that runs out of them`);
  },

  // The toolbar stays in sight and usable when the list is scrolled
  async toolbar(browser) {
    const { page } = await opened(browser, { viewport: { width: 1280, height: 520 } });
    await page.evaluate(() => scrollTo(0, 420));
    await page.waitForTimeout(100);
    const seen = await page.evaluate(() => {
      const header = document.querySelector(".site-header").getBoundingClientRect();
      const bar = document.querySelector(".toolbar").getBoundingClientRect();
      const button = document.getElementById("new-order");
      const box = button.getBoundingClientRect();
      const top = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
      return { scrolled: scrollY, under: Math.round(header.bottom - bar.top), inView: bar.top >= 0 && bar.bottom <= innerHeight, reachable: top === button };
    });
    must(seen.scrolled > 300, "the page scrolls (the check needs a list longer than the window)");
    must(seen.inView && seen.under <= 1, `after scrolling the toolbar is ${seen.under}px under the header`);
    must(seen.reachable, "after scrolling the New order button is covered by something");
    await page.click("#new-order", { timeout: 2000 });
    must(await page.locator("#order-dialog").evaluate((dialog) => dialog.open), "New order opens the dialog after scrolling");
  },

  // In the dark scheme every row of the list can be read
  async dark(browser) {
    const { page } = await opened(browser, { colorScheme: "dark" });
    const poor = await page.$$eval("#rows tr", (rows) => {
      const parse = (colour) => colour.match(/[\d.]+/g).map(Number);
      const light = ([r, g, b]) => [r, g, b].map((v) => v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((sum, v, at) => sum + v * [0.2126, 0.7152, 0.0722][at], 0);
      const behind = (element) => {
        for (let at = element; at; at = at.parentElement) {
          const colour = parse(getComputedStyle(at).backgroundColor);
          if (colour.length < 4 || colour[3] > 0.5) return colour;
        }
        return [255, 255, 255];
      };
      return rows.flatMap((row) =>
        [...row.querySelectorAll("th, td, .sub")].flatMap((cell) => {
          const [a, b] = [light(parse(getComputedStyle(cell).color)), light(behind(cell))];
          const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
          return ratio >= 4.5 ? [] : [`#${row.dataset.id} ${ratio.toFixed(1)}:1`];
        }),
      );
    });
    must(poor.length === 0, `in the dark scheme the text is too faint to read in ${poor.length} cells, such as order ${poor.slice(0, 3).join(", ")}`);
    const page_ = await page.evaluate(() => getComputedStyle(document.body).backgroundColor.match(/\d+/g).map(Number));
    must(page_[0] < 80, "the page itself is dark in the dark scheme");
  },
};

// The ones that change the orders go last when all are run against one server
const ORDER = ["sort", "guest", "search", "keyboard", "filter", "phone", "toolbar", "dark", "revenue", "form"];
const browser = await chromium.launch();
let failed = 0;
try {
  // The form adds an order, so it goes last when all are run against one server
  for (const name of task === "all" ? ORDER : [task]) {
    must(checks[name], `no check called ${name}`);
    try {
      await checks[name](browser);
      if (task === "all") console.log(`${name}: ok`);
    } catch (problem) {
      failed += 1;
      console.log(`${name}: ${problem.message.split("\n")[0]}`);
    }
  }
  if (shot) {
    const { page } = await opened(browser, shot.includes("phone") ? { viewport: { width: 390, height: 800 } } : shot.includes("dark") ? { colorScheme: "dark" } : {});
    await page.click('#rows tr[data-id="1005"] th').catch(() => {});
    await page.screenshot({ path: shot });
  }
} finally {
  await browser.close();
  server?.kill();
}
if (!failed && task !== "all") console.log("ok");
process.exit(failed ? 1 : 0);

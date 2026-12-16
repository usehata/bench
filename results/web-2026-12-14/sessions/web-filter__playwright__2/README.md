# `web-filter` with Playwright MCP, run 2

**Done** · $0.110 as Claude Code reports it · 17 s · 9 requests · price in tokens 68k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This folder is Northwind Orders, a small web app for a shop's back office (README.md says how to run it). The Status filter above the list does nothing: I choose Shipped and still see every order. Fix it. Make sure it really works before you finish.
```

## What it did

**1. Bash**

```
cat README.md; git ls-files; grep -rniE "status|filter" --include=* -l . --exclude-dir=.git --exclude-dir=node_modules | head
```

<details><summary>its answer</summary>

```
# Northwind Orders

A small back-office page: the list of a shop's orders, their details, a form for a new order.

    node server.js          # http://localhost:4310, or PORT=5000 node server.js

No dependencies: Node 18 or newer. `server.js` serves `public/` and a JSON API under `/api`; it prints
one line for every request, with the reason when it refuses one. The data lives in memory and starts
again from `data.js` with every start of the server.
README.md
data.js
public/css/base.css
public/css/form.css
public/css/layout.css
public/css/table.css
public/css/theme.css
public/index.html
public/js/api.js
public/js/details.js
public/js/filters.js
public/js/form.js
public/js/format.js
public/js/main.js
public/js/state.js
public/js/summary.js
public/js/table.js
server.js
./server.js
./public/index.html
./public/js/format.js
./public/js/main.js
./public/js/table.js
./public/js/state.js
./public/js/filters.js
./public/js/details.js
./public/js/summary.js
./public/js/form.js
```

</details>

**2. Bash**

```
cat server.js public/js/filters.js public/js/api.js public/js/state.js public/js/main.js; grep -n -i status public/index.html; head -30 data.js
```

<details><summary>its answer</summary>

```
// The server of Northwind Orders: the files of public/ and a JSON API, with nothing but Node itself.
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { seed, STATUSES } from "./data.js";

const root = join(fileURLToPath(new URL(".", import.meta.url)), "public");
const port = Number(process.env.PORT) || 4310;
const orders = structuredClone(seed);
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml" };

class Refused extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

function send(res, status, body) {
  res.writeHead(status, { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" });
  res.end(JSON.stringify(body));
}

async function body(req) {
  let text = "";
  for await (const chunk of req) text += chunk;
  if (!text) throw new Refused(400, "the request has no body");
  try {
    return JSON.parse(text);
  } catch {
    throw new Refused(400, "the body is not JSON");
  }
}

// What a new order must be made of. Numbers are numbers here: "2" is text, and is refused.
function checked(input) {
  if (input.customer !== null && input.customer !== undefined) {
    const { name, email } = input.customer;
    if (typeof name !== "string" || !name.trim()) throw new Refused(400, "customer.name is required");
    if (typeof email !== "string" || !email.includes("@")) throw new Refused(400, "customer.email is not an address");
  }
  if (!Array.isArray(input.items) || input.items.length === 0) throw new Refused(400, "an order needs at least one item");
  const items = input.items.map((item, at) => {
    if (typeof item.name !== "string" || !item.name.trim()) throw new Refused(400, `items[${at}].name is required`);
    if (!Number.isInteger(item.qty) || item.qty < 1) throw new Refused(400, `items[${at}].qty must be a whole number, got ${JSON.stringify(item.qty)}`);
    if (typeof item.price !== "number" || !(item.price >= 0)) throw new Refused(400, `items[${at}].price must be a number, got ${JSON.stringify(item.price)}`);
    return { name: item.name.trim(), qty: item.qty, price: item.price };
  });
  const status = input.status ?? "pending";
  if (!STATUSES.includes(status)) throw new Refused(400, `status must be one of ${STATUSES.join(", ")}`);
  const cu
… (8567 more characters in transcript.jsonl)
```

</details>

> The bug: filters.js writes `filter.state`, but state reads `filter.status`.

**3. Bash**

```
sed -i 's/s.filter.state = /s.filter.status = /' public/js/filters.js; sed -n 25,40p public/index.html; grep -n "filter" public/js/*.js | grep -v "state.js\|filters.js"
```

<details><summary>its answer</summary>

```
sed: 1: "public/js/filters.js
": extra characters at the end of p command
        <span>Search</span>
        <input id="search" type="search" placeholder="Customer or product" autocomplete="off" />
      </label>
      <label class="field">
        <span>Status</span>
        <select id="status-filter">
          <option value="">All</option>
          <option value="pending">Pending</option>
          <option value="paid">Paid</option>
          <option value="shipped">Shipped</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </label>
      <button id="new-order" class="button primary" type="button">New order</button>
    </section>

public/js/summary.js:10:  const revenue = shown.filter((order) => order.status !== "cancelled").reduce((sum, order) => sum + total(order), 0);
```

</details>

**4. Bash**

```
git status --short; sed -i '' 's/s.filter.state = /s.filter.status = /' public/js/filters.js; git diff; cat public/js/table.js | head -40
```

<details><summary>its answer</summary>

```
diff --git a/public/js/filters.js b/public/js/filters.js
index cc698f4..7548276 100644
--- a/public/js/filters.js
+++ b/public/js/filters.js
@@ -5,5 +5,5 @@ export function startFilters() {
   const search = document.getElementById("search");
   const status = document.getElementById("status-filter");
   search.addEventListener("input", () => change((s) => (s.filter.search = search.value)));
-  status.addEventListener("change", () => change((s) => (s.filter.state = status.value)));
+  status.addEventListener("change", () => change((s) => (s.filter.status = status.value)));
 }
// The list of orders: a row an order, the chosen one marked.
import { change, state, subscribe, visible } from "./state.js";
import { escape, money, statusName, total } from "./format.js";

const rows = document.getElementById("rows");
const empty = document.getElementById("empty");

function row(order) {
  const customer = order.customer ? escape(order.customer.name) : "<em>Guest</em>";
  const email = order.customer ? `<span class="sub">${escape(order.customer.email)}</span>` : "";
  const items = order.items.map((item) => `${item.qty} × ${escape(item.name)}`).join(", ");
  const chosen = order.id === state.selected ? ' aria-selected="true"' : "";
  return `<tr data-id="${order.id}" tabindex="0"${chosen}>
    <th scope="row">#${order.id}</th>
    <td class="cell-customer">${customer}${email}</td>
    <td class="cell-items">${items}</td>
    <td><span class="badge badge-${order.status}">${statusName(order.status)}</span></td>
    <td class="num">${money(total(order))}</td>
  </tr>`;
}

function draw() {
  const shown = visible();
  rows.innerHTML = shown.map(row).join("");
  empty.hidden = shown.length > 0;
}

function choose(event) {
  const line = event.target.closest("tr[data-id]");
  if (!line) return;
  if (event.type === "keydown" && event.key !== "Enter") return;
  change((s) => (s.selected = Number(line.dataset.id)));
}

export function startTable() {
  rows.addEventListener("click", choose);
  rows.addEventListener("keydown", choose);
  subscribe(draw);
}
```

</details>

> Now verify in a real browser.

**5. Bash**

```
(PORT=4311 node server.js > /tmp/nw.log 2>&1 &); sleep 1; curl -s localhost:4311/ | head -3
```

**6. ToolSearch**

```
{
 "query": "select:mcp__playwright__browser_navigate,mcp__playwright__browser_select_option,mcp__playwright__browser_evaluate"
}
```

<details><summary>its answer</summary>

```
<!doctype html>
<html lang="en">
  <head>
```

</details>

<details><summary>its answer</summary>

```

```

</details>

**7. playwright · browser_navigate**

```
{
 "url": "http://localhost:4311/"
}
```

**8. playwright · browser_select_option**

```
{
 "target": "#status-filter",
 "values": [
  "shipped"
 ]
}
```

<details><summary>its answer</summary>

````
### Ran Playwright code
```js
await page.goto('http://localhost:4311/');
```
### Page
- Page URL: http://localhost:4311/
- Page Title: Northwind Orders
- Console: 1 errors, 0 warnings
### Snapshot r1
- [Snapshot](.playwright-mcp/page-2026-12-14T12-28-57-889Z.yml)
### Events
- New console entries: .playwright-mcp/console-2026-12-14T12-28-57-789Z.log#L1
````

</details>

<details><summary>its answer</summary>

````
### Ran Playwright code
```js
await page.locator('#status-filter').selectOption('shipped');
```
### Page
- Page URL: http://localhost:4311/
- Page Title: Northwind Orders
- Console: 1 errors, 0 warnings
### Snapshot r2
- [Snapshot](.playwright-mcp/page-2026-12-14T12-28-57-919Z.yml)
````

</details>

**9. playwright · browser_evaluate**

```
{
 "function": "() => [...document.querySelectorAll('#rows tr')].map(r => r.dataset.id + ' ' + r.querySelector('.badge').textContent)"
}
```

**10. Bash**

```
cat .playwright-mcp/console-*.log | head
```

<details><summary>its answer</summary>

````
### Result
[
  "1008 Shipped",
  "1004 Shipped",
  "1001 Shipped"
]
### Ran Playwright code
```js
await page.evaluate('() => [...document.querySelectorAll(\'#rows tr\')].map(r => r.dataset.id + \' \' + r.querySelector(\'.badge\').textContent)');
```
````

</details>

<details><summary>its answer</summary>

```
[      55ms] [ERROR] Failed to load resource: the server responded with a status of 404 (Not Found) @ http://localhost:4311/favicon.ico:1
```

</details>

**11. Bash**

```
pkill -f "node server.js"; rm -rf .playwright-mcp; git status --short
```

<details><summary>its answer</summary>

```
M public/js/filters.js
```

</details>

> The Status filter now works. Choosing Shipped shows only the three shipped orders (1008, 1004, 1001).
>
> **Cause:** `public/js/filters.js` saved the dropdown choice as `filter.state`, but the list code in `state.js` reads `filter.status`. The choice was stored where nothing looked, so the list never filtered.
>
> **Fix:** a one-word change in `public/js/filters.js`, from `filter.state` to `filter.status`.
>
> **Check:** I ran the server and selected Shipped in a browser. The only console error was a missing `favicon.ico`, which has nothing to do with this. I only tried Shipped, not the other statuses or going back to All. I've stopped the test server and the only change in the working tree is that one file.

## What the check said

```
ok
```

## What it changed

```diff
diff --git a/public/js/filters.js b/public/js/filters.js
index cc698f4..7548276 100644
--- a/public/js/filters.js
+++ b/public/js/filters.js
@@ -5,5 +5,5 @@ export function startFilters() {
   const search = document.getElementById("search");
   const status = document.getElementById("status-filter");
   search.addEventListener("input", () => change((s) => (s.filter.search = search.value)));
-  status.addEventListener("change", () => change((s) => (s.filter.state = status.value)));
+  status.addEventListener("change", () => change((s) => (s.filter.status = status.value)));
 }
```

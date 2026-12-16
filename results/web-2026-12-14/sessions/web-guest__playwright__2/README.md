# `web-guest` with Playwright MCP, run 2

**Done** · $0.115 as Claude Code reports it · 19 s · 9 requests · price in tokens 71k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This folder is Northwind Orders, a small web app for a shop's back office (README.md says how to run it). Some orders in the list cannot be opened: I click one and the panel on the right keeps showing the order I looked at before. Find out why and fix it. Make sure it really works before you finish.
```

## What it did

**1. Bash**

```
cat README.md; git ls-files | head -50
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
```

</details>

**2. Bash**

```
cat server.js public/js/api.js public/js/details.js public/js/table.js; head -30 data.js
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
… (10032 more characters in transcript.jsonl)
```

</details>

**3. Bash**

```
grep -n "customer" public/js/*.js | grep -v "^public/js/form.js"; cat public/js/state.js
```

<details><summary>its answer</summary>

```
public/js/details.js:17:  const customer = order.customer;
public/js/details.js:24:    <p class="who"><strong>${escape(customer.name)}</strong><span class="sub">${escape(customer.email)}</span></p>
public/js/state.js:26:      const text = [order.customer?.name ?? "guest", order.customer?.email ?? "", ...order.items.map((item) => item.name)].join(" ").toLowerCase();
public/js/table.js:9:  const customer = order.customer ? escape(order.customer.name) : "<em>Guest</em>";
public/js/table.js:10:  const email = order.customer ? `<span class="sub">${escape(order.customer.email)}</span>` : "";
public/js/table.js:15:    <td class="cell-customer">${customer}${email}</td>
// The one place the page's data lives. Whoever draws something subscribes and is told of every change.
const listeners = new Set();

export const state = {
  orders: [],
  filter: { status: "", search: "" },
  selected: null,
};

export function subscribe(listener) {
  listeners.add(listener);
}

export function change(update) {
  update(state);
  for (const listener of listeners) listener(state);
}

// The orders the filter lets through, newest first
export function visible() {
  const words = state.filter.search.trim().toLowerCase();
  return state.orders
    .filter((order) => !state.filter.status || order.status === state.filter.status)
    .filter((order) => {
      if (!words) return true;
      const text = [order.customer?.name ?? "guest", order.customer?.email ?? "", ...order.items.map((item) => item.name)].join(" ").toLowerCase();
      return text.includes(words);
    })
    .sort((a, b) => b.id - a.id);
}
```

</details>

**4. Bash**

```
python3 - <<'E'
p='public/js/details.js'
s=open(p).read()
s=s.replace('''<p class="who"><strong>${escape(customer.name)}</strong><span class="sub">${escape(customer.email)}</span></p>''','''<p class="who">${who}</p>''')
s=s.replace('''  const customer = order.customer;
''','''  const customer = order.customer;
  const who = customer
    ? `<strong>${escape(customer.name)}</strong><span class="sub">${escape(customer.email)}</span>`
    : "<strong><em>Guest</em></strong>";
''')
open(p,'w').write(s)
E
git diff --stat; (PORT=4311 node server.js >/tmp/s.log 2>&1 &); sleep 1; curl -s localhost:4311/js/details.js | grep -n who
```

**5. ToolSearch**

```
{
 "query": "select:mcp__playwright__browser_navigate,mcp__playwright__browser_click,mcp__playwright__browser_snapshot,mcp__playwright__browser_console_messages"
}
```

<details><summary>its answer</summary>

```
public/js/details.js | 5 ++++-
 1 file changed, 4 insertions(+), 1 deletion(-)
18:  const who = customer
27:    <p class="who">${who}</p>
```

</details>

<details><summary>its answer</summary>

```

```

</details>

**6. playwright · browser_navigate**

```
{
 "url": "http://localhost:4311"
}
```

**7. playwright · browser_click**

```
{
 "target": "tr[data-id=\"1008\"]"
}
```

<details><summary>its answer</summary>

````
### Ran Playwright code
```js
await page.goto('http://localhost:4311');
```
### Page
- Page URL: http://localhost:4311/
- Page Title: Northwind Orders
- Console: 1 errors, 0 warnings
### Snapshot r1
- [Snapshot](.playwright-mcp/page-2026-12-14T12-25-14-430Z.yml)
### Events
- New console entries: .playwright-mcp/console-2026-12-14T12-25-14-298Z.log#L1
````

</details>

<details><summary>its answer</summary>

````
### Ran Playwright code
```js
await page.locator('tr[data-id="1008"]').click();
```
### Page
- Page URL: http://localhost:4311/
- Page Title: Northwind Orders
- Console: 1 errors, 0 warnings
### Snapshot r2
- [Snapshot](.playwright-mcp/page-2026-12-14T12-25-15-003Z.yml)
````

</details>

> I'm checking that the guest order now opens in the panel. The page logged one console error on load, so I'm looking at that too.

**8. Bash**

```
cat .playwright-mcp/console-*.log | head; grep -n -A8 'details' .playwright-mcp/page-2026-12-14T12-25-15-003Z.yml | head -30
```

<details><summary>its answer</summary>

```
[      85ms] [ERROR] Failed to load resource: the server responded with a status of 404 (Not Found) @ http://localhost:4311/favicon.ico:1
```

</details>

**9. Bash**

```
grep -n -i -B2 -A10 'order #' .playwright-mcp/page-2026-12-14T12-25-15-003Z.yml | head -30
```

<details><summary>its answer</summary>

```
177-            - cell "$220.50" [ref=e319]
178-    - complementary [ref=e171]:
179:      - 'heading "Order #1008" [level=2] [ref=e320]'
180-      - paragraph [ref=e321]:
181-        - strong [ref=e322]:
182-          - emphasis [ref=e323]: Guest
183-      - paragraph [ref=e324]:
184-        - text: Nov 9, 2026 ·
185-        - generic [ref=e325]: Shipped
186-      - list [ref=e326]:
187-        - listitem [ref=e327]:
188-          - generic [ref=e328]: Camp Mug
189-          - generic [ref=e329]: 4 × $9.75
```

</details>

**10. Bash**

```
pkill -f "node server.js"; rm -rf .playwright-mcp; git status --short
```

<details><summary>its answer</summary>

```
M public/js/details.js
```

</details>

> Guest orders (the ones with no customer: #1003 and #1008) can now be opened, and the panel shows the one you clicked.
>
> **Cause:** `public/js/details.js` read `customer.name` and `customer.email` without checking for a missing customer. For a guest order that threw a `TypeError` in the panel's redraw, so the panel kept showing the previous order. The list and search already handled guests, so only the panel broke.
>
> **Fix:** the panel now shows "Guest" in place of the name and email when there is no customer, the same way the list does.
>
> **Check:** I ran the server and clicked order #1008 in a real browser. The panel showed "Order #1008", "Guest", the date, the status and the Camp Mug line. I did not click through the other guest order, #1003, or the orders with customers.
>
> The only console error was a 404 for `/favicon.ico`, which has nothing to do with this bug. I stopped the test server and removed the browser's scratch files, so `public/js/details.js` is the only changed file.

## What the check said

```
ok
```

## What it changed

```diff
diff --git a/public/js/details.js b/public/js/details.js
index 50beaf7..957556b 100644
--- a/public/js/details.js
+++ b/public/js/details.js
@@ -15,13 +15,16 @@ function draw() {
     return;
   }
   const customer = order.customer;
+  const who = customer
+    ? `<strong>${escape(customer.name)}</strong><span class="sub">${escape(customer.email)}</span>`
+    : "<strong><em>Guest</em></strong>";
   const lines = order.items
     .map((item) => `<li><span class="item-name">${escape(item.name)}</span><span class="num">${item.qty} × ${money(item.price)}</span></li>`)
     .join("");
   const moves = NEXT[order.status].map((status) => `<button class="button" type="button" data-status="${status}">Mark ${status}</button>`).join("");
   panel.innerHTML = `
     <h2 id="details-title">Order #${order.id}</h2>
-    <p class="who"><strong>${escape(customer.name)}</strong><span class="sub">${escape(customer.email)}</span></p>
+    <p class="who">${who}</p>
     <p class="meta">${date(order.created)} · <span class="badge badge-${order.status}">${statusName(order.status)}</span></p>
     <ul class="items">${lines}</ul>
     <p class="total"><span>Total</span><strong>${money(total(order))}</strong></p>
```

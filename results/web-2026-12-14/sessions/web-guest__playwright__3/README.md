# `web-guest` with Playwright MCP, run 3

**Done** · $0.125 as Claude Code reports it · 20 s · 10 requests · price in tokens 77k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This folder is Northwind Orders, a small web app for a shop's back office (README.md says how to run it). Some orders in the list cannot be opened: I click one and the panel on the right keeps showing the order I looked at before. Find out why and fix it. Make sure it really works before you finish.
```

## What it did

**1. Bash**

```
cat README.md && git ls-files | head -50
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
cat server.js public/js/api.js public/js/details.js public/js/table.js public/js/main.js; head -40 data.js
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
… (10471 more characters in transcript.jsonl)
```

</details>

**3. Bash**

```
grep -n "customer" public/js/*.js | grep -v "^public/js/table.js"; cat public/js/state.js
```

<details><summary>its answer</summary>

```
public/js/details.js:17:  const customer = order.customer;
public/js/details.js:24:    <p class="who"><strong>${escape(customer.name)}</strong><span class="sub">${escape(customer.email)}</span></p>
public/js/form.js:1:// The dialog for a new order: one customer, one product.
public/js/form.js:18:    customer: { name: field.name.value, email: field.email.value },
public/js/state.js:26:      const text = [order.customer?.name ?? "guest", order.customer?.email ?? "", ...order.items.map((item) => item.name)].join(" ").toLowerCase();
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

**4. bash**

```
cd /Users/USER/.cache/hata-bench/copy && python3 - <<'E'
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
git diff --stat
```

<details><summary>its answer</summary>

```
<tool_use_error>Error: No such tool available: bash. Tool names are case-sensitive: call Bash instead.</tool_use_error>
```

</details>

**5. Bash**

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
git diff --stat
```

<details><summary>its answer</summary>

```
public/js/details.js | 5 ++++-
 1 file changed, 4 insertions(+), 1 deletion(-)
```

</details>

> Fix is in; now I'll verify it in a real browser by clicking the guest orders.

**6. Bash**

```
(PORT=4311 node server.js > /tmp/nw.log 2>&1 &) ; sleep 1; curl -s localhost:4311/api/orders/1003 | head -c 200
```

**7. ToolSearch**

```
{
 "query": "select:mcp__playwright__browser_navigate,mcp__playwright__browser_click,mcp__playwright__browser_evaluate,mcp__playwright__browser_console_messages"
}
```

<details><summary>its answer</summary>

```
{"id":1003,"customer":null,"status":"paid","created":"2026-11-03","items":[{"name":"Headlamp 300","qty":2,"price":34.25}]}
```

</details>

<details><summary>its answer</summary>

```

```

</details>

**8. playwright · browser_navigate**

```
{
 "url": "http://localhost:4311"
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
- [Snapshot](.playwright-mcp/page-2026-12-14T12-42-26-124Z.yml)
### Events
- New console entries: .playwright-mcp/console-2026-12-14T12-42-26-034Z.log#L1
````

</details>

**9. playwright · browser_evaluate**

```
{
 "function": "async () => { const out=[]; for (const id of [1003,1008,1002,1005]) { document.querySelector(`tr[data-id=\"${id}\"]`).click(); await new Promise(r=>setTimeout(r,50)); out.push([id, document.getElementById('details-title')?.textContent, document.querySelector('#details .who')?.textContent]); } return out; }"
}
```

**10. playwright · browser_console_messages**

```
{
 "level": "error"
}
```

<details><summary>its answer</summary>

````
### Result
[
  [
    1003,
    "Order #1003",
    "Guest"
  ],
  [
    1008,
    "Order #1008",
    "Guest"
  ],
  [
    1002,
    "Order #1002",
    "Tomasz Wieczorektomasz@wieczorek.example"
  ],
  [
    1005,
    "Order #1005",
    "Bartholomew Featherstonehaugh-Cholmondeleybartholomew.featherstonehaugh.cholmondeley@correspondence.longdomain-example.org"
  ]
]
### Ran Playwright code
```js
await page.evaluate('async () => { const out=[]; for (const id of [1003,1008,1002,1005]) { document.querySelector(`tr[data-id="${id}"]`).click(); await new Promise(r=>setTimeout(r,50)); out.push([id, document.getElementById(\'details-title\')?.textContent, document.querySelector(\'#details .who\')?.textContent]); } return out; }');
```
````

</details>

<details><summary>its answer</summary>

```
### Result
Total messages: 1 (Errors: 1, Warnings: 0)

[ERROR] Failed to load resource: the server responded with a status of 404 (Not Found) @ http://localhost:4311/favicon.ico:1
```

</details>

**11. Bash**

```
pkill -f "node server.js"; cd /Users/USER/.cache/hata-bench/copy && git status --short
```

<details><summary>its answer</summary>

```
M public/js/details.js
```

</details>

> Guest orders (#1003 and #1008, the ones placed without an account) can now be opened, and the panel shows the order you clicked.
>
> **Cause:** those orders have `customer: null`. `public/js/details.js` read `customer.name` without checking for that, so drawing the panel threw an error. The panel kept the previous order, and the error also stopped the listeners that run after it. The list and search already handled guests.
>
> **Fix:** the panel now shows "Guest" when there is no customer, the same as the list does. The change is in `public/js/details.js`.
>
> **Check:** I ran the app in a browser and clicked #1003, #1008, #1002 and #1005, the last one being the order with the very long name and email. Each showed its own title and customer in the panel. The only console error was a missing `favicon.ico`, which has nothing to do with this.
>
> I didn't try the status buttons on a guest order. I stopped the test server and haven't committed anything.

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

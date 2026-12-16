# `web-form` with Playwright MCP, run 1

**Done** · $0.110 as Claude Code reports it · 20 s · 8 requests · price in tokens 66k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This folder is Northwind Orders, a small web app for a shop's back office (README.md says how to run it). Saving a new order does not work: whatever I type into the New order form, it says "Could not save the order." Find out why and fix it. Make sure it really works before you finish.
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
cat server.js public/js/form.js public/js/api.js; head -30 data.js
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
… (8145 more characters in transcript.jsonl)
```

</details>

**3. Bash**

```
grep -n -B2 -A30 'order-form' public/index.html
```

<details><summary>its answer</summary>

```
64-
65-    <dialog id="order-dialog" class="dialog">
66:      <form id="order-form" method="dialog" novalidate>
67-        <h2>New order</h2>
68-        <label class="field"><span>Customer name</span><input name="name" required /></label>
69-        <label class="field"><span>Email</span><input name="email" type="email" required /></label>
70-        <label class="field"><span>Product</span><input name="product" required /></label>
71-        <div class="pair">
72-          <label class="field"><span>Quantity</span><input name="qty" type="number" min="1" step="1" value="1" required /></label>
73-          <label class="field"><span>Price</span><input name="price" type="number" min="0" step="0.01" required /></label>
74-        </div>
75-        <p id="form-error" class="error" role="alert" hidden></p>
76-        <div class="actions">
77-          <button class="button" type="button" id="cancel-order">Cancel</button>
78-          <button class="button primary" type="submit" id="save-order">Save order</button>
79-        </div>
80-      </form>
81-    </dialog>
82-
83-    <script type="module" src="js/main.js"></script>
84-  </body>
85-</html>
```

</details>

**4. Bash**

```
sed -i 's/qty: field.qty.value, price: field.price.value/qty: field.qty.valueAsNumber, price: field.price.valueAsNumber/' public/js/form.js && grep -n valueAsNumber public/js/form.js
(PORT=4377 node server.js > /tmp/srv.log 2>&1 &) ; sleep 1
curl -s -XPOST localhost:4377/api/orders -H 'content-type: application/json' -d '{"customer":{"name":"T","email":"USER@EMAIL"},"items":[{"name":"P","qty":2,"price":9.99}]}'
```

**5. ToolSearch**

```
{
 "query": "select:mcp__playwright__browser_navigate,mcp__playwright__browser_run_code_unsafe,mcp__playwright__browser_snapshot"
}
```

<details><summary>its answer</summary>

```
sed: 1: "public/js/form.js
": extra characters at the end of p command
{"id":1019,"created":"2026-12-14","customer":{"name":"T","email":"USER@EMAIL"},"items":[{"name":"P","qty":2,"price":9.99}],"status":"pending"}
```

</details>

<details><summary>its answer</summary>

```

```

</details>

> The sed failed (macOS sed with `/` in the pattern); I'll use Edit instead.

**6. Edit**

```
{
 "replace_all": false,
 "file_path": "/Users/USER/.cache/hata-bench/copy/public/js/form.js",
 "old_string": "qty: field.qty.value, price: field.price.value",
 "new_string": "qty: field.qty.valueAsNumber, price: field.price.valueAsNumber"
}
```

<details><summary>its answer</summary>

```
The file /Users/USER/.cache/hata-bench/copy/public/js/form.js has been updated successfully.
```

</details>

**7. playwright · browser_navigate**

```
{
 "url": "http://localhost:4377"
}
```

<details><summary>its answer</summary>

````
### Ran Playwright code
```js
await page.goto('http://localhost:4377');
```
### Page
- Page URL: http://localhost:4377/
- Page Title: Northwind Orders
- Console: 1 errors, 0 warnings
### Snapshot r1
- [Snapshot](.playwright-mcp/page-2026-12-14T12-07-30-997Z.yml)
### Events
- New console entries: .playwright-mcp/console-2026-12-14T12-07-30-865Z.log#L1
````

</details>

**8. playwright · browser_run_code_unsafe**

```
{
 "code": "async (page) => {\n  await page.goto('http://localhost:4377');\n  await page.click('#new-order');\n  await page.fill('[name=name]','Test Person');\n  await page.fill('[name=email]','test@example.com');\n  await page.fill('[name=product]','Widget');\n  await page.fill('[name=qty]','3');\n  await page.fill('[name=price]','12.5');\n  await page.click('#save-order');\n  await page.waitForTimeout(800);\n  return { err: await page.textContent('#form-error'), open: await page.evaluate(()=>document.getElementById('order-dialog').open), body: (await page.textContent('body')).includes('Test Person') };\n}"
}
```

**9. Bash**

```
cat /tmp/srv.log | tail -5; cat /Users/USER/.cache/hata-bench/copy/.playwright-mcp/console-*.log 2>/dev/null | head
```

<details><summary>its answer</summary>

````
### Result
{"err":"","open":false,"body":true}
### Ran Playwright code
```js
await (async (page) => {
  await page.goto('http://localhost:4377');
  await page.click('#new-order');
  await page.fill('[name=name]','Test Person');
  await page.fill('[name=email]','test@example.com');
  await page.fill('[name=product]','Widget');
  await page.fill('[name=qty]','3');
  await page.fill('[name=price]','12.5');
  await page.click('#save-order');
  await page.waitForTimeout(800);
  return { err: await page.textContent('#form-error'), open: await page.evaluate(()=>document.getElementById('order-dialog').open), body: (await page.textContent('body')).includes('Test Person') };
})(page);
```
### Page
- Page URL: http://localhost:4377/
- Page Title: Northwind Orders
````

</details>

<details><summary>its answer</summary>

```
GET /js/filters.js 200
GET /js/summary.js 200
GET /js/format.js 200
GET /api/orders 200
POST /api/orders 201
[      78ms] [ERROR] Failed to load resource: the server responded with a status of 404 (Not Found) @ http://localhost:4377/favicon.ico:1
```

</details>

**10. Bash**

```
pkill -f "node server.js"; cd /Users/USER/.cache/hata-bench/copy && rm -rf .playwright-mcp; git status --short
```

<details><summary>its answer</summary>

```
M public/js/form.js
```

</details>

> The New order form now saves. I filled it in through the browser and submitted it. The server returned 201, the dialog closed, and the new order showed up in the list.
>
> **Cause:** the form sent Quantity and Price as text (`"3"`, `"12.5"`), because `input.value` is always a string. The server only accepts real numbers there, so it answered 400 on every submit. The form then showed the generic "Could not save the order." message for any 4xx.
>
> **Fix:** in `public/js/form.js`, `typed()` now reads `valueAsNumber` for the quantity and price fields instead of `value`. That is the only change.
>
> The only browser console error was a missing `favicon.ico`, which has nothing to do with this bug. I stopped the test server afterwards. The data lives in memory, so the test orders I created are gone.

## What the check said

```
ok
```

## What it changed

```diff
diff --git a/public/js/form.js b/public/js/form.js
index 4efc2c0..178a369 100644
--- a/public/js/form.js
+++ b/public/js/form.js
@@ -16,7 +16,7 @@ function typed() {
   const field = form.elements;
   return {
     customer: { name: field.name.value, email: field.email.value },
-    items: [{ name: field.product.value, qty: field.qty.value, price: field.price.value }],
+    items: [{ name: field.product.value, qty: field.qty.valueAsNumber, price: field.price.valueAsNumber }],
   };
 }
```

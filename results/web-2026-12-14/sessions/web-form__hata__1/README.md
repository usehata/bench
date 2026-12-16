# `web-form` with Hata, run 1

**Done** · $0.094 as Claude Code reports it · 22 s · 6 requests · price in tokens 56k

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
grep -n -B2 -A30 'order-form' public/index.html | head -80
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

> The form sends quantity and price as text (`"1"`), and the server only accepts numbers. I'll convert them on the client.

**4. Bash**

```
sed -i '' 's/qty: field.qty.value, price: field.price.value/qty: field.qty.valueAsNumber, price: field.price.valueAsNumber/' public/js/form.js && grep -n valueAsNumber public/js/form.js
(PORT=4377 node server.js > /tmp/nw.log 2>&1 &) ; sleep 1
```

<details><summary>its answer</summary>

```
19:    items: [{ name: field.product.value, qty: field.qty.valueAsNumber, price: field.price.valueAsNumber }],
```

</details>

**5. hata · browser_eval**

```
{
 "url": "http://localhost:4377",
 "script": "document.getElementById('new-order').click();\nconst f=document.getElementById('order-form').elements;\nf.name.value='Test Person';f.email.value='t@example.com';f.product.value='Widget';f.qty.value='2';f.price.value='9.99';\ndocument.getElementById('save-order').click();\nawait new Promise(r=>setTimeout(r,800));\nreturn {err:document.getElementById('form-error').textContent, open:document.getElementById('order-dialog').open, body:document.body.innerText.includes('Test Person')}"
}
```

<details><summary>its answer</summary>

```
{"err":"","open":false,"body":true}
```

</details>

**6. Bash**

```
cat /tmp/nw.log; pkill -f "node server.js"
```

<details><summary>its answer</summary>

```
Northwind Orders on http://localhost:4377
GET / 200
GET /css/theme.css 200
GET /css/base.css 200
GET /css/table.css 200
GET /css/layout.css 200
GET /css/form.css 200
GET /js/main.js 200
GET /js/api.js 200
GET /js/state.js 200
GET /js/table.js 200
GET /js/details.js 200
GET /js/form.js 200
GET /js/filters.js 200
GET /js/summary.js 200
GET /js/format.js 200
GET /api/orders 200
POST /api/orders 201
```

</details>

> Saving a new order works now.
>
> **Cause:** the form sent Quantity and Price as text (`"2"`, `"9.99"`) because it read `.value`. The server only accepts real numbers there, so it refused every order with a 400. The form showed a generic "Could not save the order." for that refusal.
>
> **Fix:** in `public/js/form.js`, `typed()` now reads `field.qty.valueAsNumber` and `field.price.valueAsNumber`.
>
> **Check:** I started the server and filled in and submitted the New order form in a browser. The server logged `POST /api/orders 201`. The dialog closed and the new order showed up in the list. I stopped the test server afterwards.
>
> I didn't change the generic error message. A 400 refusal still just says "Could not save the order." even though the server explains the reason. Showing the server's message there would make future problems easier to spot.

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

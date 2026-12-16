# `web-form` with Hata, run 3

**Done** · $0.091 as Claude Code reports it · 13 s · 6 requests · price in tokens 54k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This folder is Northwind Orders, a small web app for a shop's back office (README.md says how to run it). Saving a new order does not work: whatever I type into the New order form, it says "Could not save the order." Find out why and fix it. Make sure it really works before you finish.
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

> The form sends `qty` and `price` as strings, and the server rejects those. I'll convert them to numbers in the form.

**3. Bash**

```
sed -i '' 's/qty: field.qty.value, price: field.price.value/qty: Number(field.qty.value), price: Number(field.price.value)/' public/js/form.js; grep -n "qty\|price" public/js/form.js public/index.html
```

<details><summary>its answer</summary>

```
public/js/form.js:19:    items: [{ name: field.product.value, qty: Number(field.qty.value), price: Number(field.price.value) }],
public/index.html:72:          <label class="field"><span>Quantity</span><input name="qty" type="number" min="1" step="1" value="1" required /></label>
public/index.html:73:          <label class="field"><span>Price</span><input name="price" type="number" min="0" step="0.01" required /></label>
```

</details>

> Now to check it in the real UI.

**4. Bash**

```
(PORT=4399 node server.js > /tmp/nw.log 2>&1 &); sleep 1; echo started
```

<details><summary>its answer</summary>

```
started
```

</details>

**5. hata · browser_eval**

```
{
 "url": "http://localhost:4399",
 "script": "document.getElementById('new-order').click();\nconst f=document.getElementById('order-form').elements;\nf.name.value='Test Person';f.email.value='t@example.com';f.product.value='Widget';f.qty.value='2';f.price.value='9.99';\ndocument.getElementById('order-form').requestSubmit();\nawait new Promise(r=>setTimeout(r,800));\nreturn {err:document.getElementById('form-error').textContent, open:document.getElementById('order-dialog').open, rows:document.body.innerText.includes('Test Person')}"
}
```

<details><summary>its answer</summary>

```
{"err":"","open":false,"rows":true}
```

</details>

**6. Bash**

```
cat /tmp/nw.log | tail -4; pkill -f "node server.js"
```

<details><summary>its answer</summary>

```
GET /js/summary.js 200
GET /js/format.js 200
GET /api/orders 200
POST /api/orders 201
```

</details>

> Saving a new order works again. In the browser, I filled in the form and submitted it, and the order showed up in the list. The server logged `POST /api/orders 201`.
>
> **Cause:** `public/js/form.js` sent the quantity and price as text (`"2"`, `"9.99"`), because that is what a form input's `.value` returns. The server's validation only accepts real numbers and answered 400 with "qty must be a whole number". The form shows "Could not save the order." for any error below 500, so the real reason was hidden.
>
> **Fix:** the form now converts both fields with `Number(...)` before sending (`public/js/form.js:19`).
>
> I didn't change the generic error message. It's what hid the real cause, so showing the server's reason for 4xx errors would make the next problem easier to find. Say if you want that.

## What the check said

```
ok
```

## What it changed

```diff
diff --git a/public/js/form.js b/public/js/form.js
index 4efc2c0..b068223 100644
--- a/public/js/form.js
+++ b/public/js/form.js
@@ -16,7 +16,7 @@ function typed() {
   const field = form.elements;
   return {
     customer: { name: field.name.value, email: field.email.value },
-    items: [{ name: field.product.value, qty: field.qty.value, price: field.price.value }],
+    items: [{ name: field.product.value, qty: Number(field.qty.value), price: Number(field.price.value) }],
   };
 }
```

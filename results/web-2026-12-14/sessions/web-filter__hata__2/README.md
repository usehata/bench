# `web-filter` with Hata, run 2

**Done** · $0.095 as Claude Code reports it · 12 s · 6 requests · price in tokens 56k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This folder is Northwind Orders, a small web app for a shop's back office (README.md says how to run it). The Status filter above the list does nothing: I choose Shipped and still see every order. Fix it. Make sure it really works before you finish.
```

## What it did

**1. Bash**

```
cat README.md && git ls-files && grep -rni status --include=* . --exclude-dir=.git -l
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
./public/js/table.js
./public/js/state.js
./public/js/filters.js
./public/js/details.js
./public/js/summary.js
./public/js/form.js
./public/js/api.js
./data.js
```

</details>

**2. Bash**

```
cat public/js/filters.js public/js/api.js public/js/state.js public/js/main.js; grep -n -i -B3 -A25 "status\|/api/orders" server.js | head -150; grep -n -i status public/index.html data.js | head -20
```

<details><summary>its answer</summary>

```
// The search box and the status filter above the list.
import { change } from "./state.js";

export function startFilters() {
  const search = document.getElementById("search");
  const status = document.getElementById("status-filter");
  search.addEventListener("input", () => change((s) => (s.filter.search = search.value)));
  status.addEventListener("change", () => change((s) => (s.filter.state = status.value)));
}
// Talking to the server. A refusal becomes an error that carries what the server said.
export class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

async function ask(path, options) {
  const response = await fetch(path, options);
  const answer = await response.json().catch(() => ({}));
  if (!response.ok) throw new ApiError(response.status, answer.error ?? response.statusText);
  return answer;
}

const json = (method, value) => ({ method, headers: { "content-type": "application/json" }, body: JSON.stringify(value) });

export const listOrders = () => ask("/api/orders");
export const createOrder = (order) => ask("/api/orders", json("POST", order));
export const setStatus = (id, status) => ask(`/api/orders/${id}`, json("PATCH", { status }));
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
import { listOrders } from "./api.js";
import { change } from "./state.js";
import { startTable } from "./table.js";
import { startDetails } from "./details.js";
import { startForm } from "./form.js";
import { startFilters } from "./filters.js";
import { startSummary } from "./summary.js";

startTable();
startDetails();
startFo
… (8561 more characters in transcript.jsonl)
```

</details>

> The bug: filters.js writes `filter.state`, but the state reads `filter.status`. I'll check the option values too.

**3. Bash**

```
sed -n 26,42p public/index.html; grep -rn "filter\.\|visible" public/js | grep -v "^public/js/state.js"
```

<details><summary>its answer</summary>

```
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

    <main class="board">
      <section class="list" aria-label="Orders">
public/js/table.js:2:import { change, state, subscribe, visible } from "./state.js";
public/js/table.js:23:  const shown = visible();
public/js/filters.js:7:  search.addEventListener("input", () => change((s) => (s.filter.search = search.value)));
public/js/filters.js:8:  status.addEventListener("change", () => change((s) => (s.filter.state = status.value)));
public/js/summary.js:2:import { subscribe, visible } from "./state.js";
public/js/summary.js:8:  const shown = visible();
```

</details>

**4. Bash**

```
sed -i '' 's/s.filter.state = /s.filter.status = /' public/js/filters.js && (PORT=4399 node server.js >/dev/null 2>&1 & echo $! > /tmp/pid); sleep 1
```

<details><summary>its answer</summary>

```
(Bash completed with no output)
```

</details>

**5. hata · browser_eval**

```
{
 "url": "http://localhost:4399",
 "script": "const rows=()=>[...document.querySelectorAll('tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' ').slice(0,70));\nconst before=rows().length;\nconst sel=document.getElementById('status-filter');\nsel.value='shipped'; sel.dispatchEvent(new Event('change',{bubbles:true}));\nawait new Promise(r=>setTimeout(r,300));\nconst shipped=rows();\nsel.value=''; sel.dispatchEvent(new Event('change',{bubbles:true}));\nawait new Promise(r=>setTimeout(r,300));\nreturn {before,shipped,after:rows().length}",
 "wait_for": "Northwind"
}
```

<details><summary>its answer</summary>

```
{"before":18,"shipped":["#1008 Guest Shipped $39.00","#1004 Priya Raman priya.raman@example.com Shipped $277.00","#1001 Ada Brooks ada.brooks@example.com Shipped $220.50"],"after":18}
```

</details>

**6. Bash**

```
kill $(cat /tmp/pid)
```

<details><summary>its answer</summary>

```
(Bash completed with no output)
```

</details>

> The Status filter now works. I tested it in the running app: choosing Shipped shows only the 3 shipped orders (#1008, #1004, #1001), and choosing All brings back all 18.
>
> The cause was a name mismatch in `public/js/filters.js`. The dropdown saved its value as `filter.state`, but the list reads `filter.status`, so the choice was never used. I changed that one word.
>
> I didn't test the other statuses, or the status filter combined with the search box. I also stopped the test server I started, so nothing is left running.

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

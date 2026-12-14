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

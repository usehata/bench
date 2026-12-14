// The panel beside the list: what is in the chosen order, and the buttons that move it on.
import { setStatus } from "./api.js";
import { change, state, subscribe } from "./state.js";
import { date, escape, money, statusName, total } from "./format.js";

const panel = document.getElementById("details");
const NEXT = { pending: ["paid", "cancelled"], paid: ["shipped", "cancelled"], shipped: [], cancelled: [] };
let drawn = null;

function draw() {
  const order = state.orders.find((o) => o.id === state.selected);
  if (!order) {
    panel.innerHTML = '<p class="hint">Choose an order to see what is in it.</p>';
    drawn = null;
    return;
  }
  const customer = order.customer ?? { name: "Guest", email: "No account: placed without signing in" };
  const lines = order.items
    .map((item) => `<li><span class="item-name">${escape(item.name)}</span><span class="num">${item.qty} × ${money(item.price)}</span></li>`)
    .join("");
  const moves = NEXT[order.status].map((status) => `<button class="button" type="button" data-status="${status}">Mark ${status}</button>`).join("");
  panel.innerHTML = `
    <h2 id="details-title">Order #${order.id}</h2>
    <p class="who"><strong>${escape(customer.name)}</strong><span class="sub">${escape(customer.email)}</span></p>
    <p class="meta">${date(order.created)} · <span class="badge badge-${order.status}">${statusName(order.status)}</span></p>
    <ul class="items">${lines}</ul>
    <p class="total"><span>Total</span><strong>${money(total(order))}</strong></p>
    <div class="moves">${moves}</div>`;
  drawn = order.id;
}

async function move(event) {
  const status = event.target.dataset?.status;
  if (!status || drawn === null) return;
  const updated = await setStatus(drawn, status);
  change((s) => (s.orders = s.orders.map((order) => (order.id === updated.id ? updated : order))));
}

export function startDetails() {
  panel.addEventListener("click", move);
  subscribe(draw);
}

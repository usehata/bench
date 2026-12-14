// The line under the list: how many orders are shown and what they come to.
import { subscribe, visible } from "./state.js";
import { money, total } from "./format.js";

const line = document.getElementById("summary");

function draw() {
  const shown = visible();
  // A cancelled order brings nothing in
  const revenue = shown.filter((order) => order.status !== "cancelled").reduce((sum, order) => sum + total(order), 0);
  line.innerHTML = `<span id="count">${shown.length} ${shown.length === 1 ? "order" : "orders"}</span><span id="revenue">${money(revenue)}</span>`;
}

export function startSummary() {
  subscribe(draw);
}

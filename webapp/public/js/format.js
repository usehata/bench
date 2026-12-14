// How numbers, dates and statuses are written on the page.
const dollars = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
const day = new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });

export const money = (amount) => dollars.format(amount);
export const date = (iso) => day.format(new Date(`${iso}T00:00:00Z`));
export const statusName = (status) => status.charAt(0).toUpperCase() + status.slice(1);

// What an order comes to: every item's price times how many of it
export const total = (order) => order.items.reduce((sum, item) => sum + item.qty * item.price, 0);

export function escape(text) {
  return String(text).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

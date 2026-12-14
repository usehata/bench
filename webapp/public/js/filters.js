// The search box and the status filter above the list.
import { change } from "./state.js";

export function startFilters() {
  const search = document.getElementById("search");
  const status = document.getElementById("status-filter");
  search.addEventListener("input", () => change((s) => (s.filter.search = search.value)));
  status.addEventListener("change", () => change((s) => (s.filter.status = status.value)));
}

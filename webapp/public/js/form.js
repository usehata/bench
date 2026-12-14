// The dialog for a new order: one customer, one product.
import { ApiError, createOrder } from "./api.js";
import { change } from "./state.js";

const dialog = document.getElementById("order-dialog");
const form = document.getElementById("order-form");
const error = document.getElementById("form-error");

function say(message) {
  error.textContent = message;
  error.hidden = !message;
}

// The order as the server wants it, from what was typed
function typed() {
  const field = form.elements;
  return {
    customer: { name: field.name.value, email: field.email.value },
    items: [{ name: field.product.value, qty: Number(field.qty.value), price: Number(field.price.value) }],
  };
}

async function save(event) {
  event.preventDefault();
  say("");
  if (!form.reportValidity()) return;
  try {
    const order = await createOrder(typed());
    change((s) => {
      s.orders = [...s.orders, order];
      s.selected = order.id;
    });
    form.reset();
    dialog.close();
  } catch (problem) {
    console.error("The order was not saved:", problem);
    say(problem instanceof ApiError && problem.status >= 500 ? "The server is having trouble. Try again in a minute." : "Could not save the order.");
  }
}

export function startForm() {
  document.getElementById("new-order").addEventListener("click", () => {
    say("");
    dialog.showModal();
  });
  document.getElementById("cancel-order").addEventListener("click", () => dialog.close());
  form.addEventListener("submit", save);
}

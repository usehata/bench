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
  const customer = input.customer ? { name: input.customer.name.trim(), email: input.customer.email.trim() } : null;
  return { customer, items, status };
}

async function api(req, res, path, query) {
  const one = path.match(/^\/api\/orders\/(\d+)$/);
  if (path === "/api/orders" && req.method === "GET") {
    const status = query.get("status");
    if (status && !STATUSES.includes(status)) throw new Refused(400, `status must be one of ${STATUSES.join(", ")}`);
    return send(res, 200, status ? orders.filter((order) => order.status === status) : orders);
  }
  if (path === "/api/orders" && req.method === "POST") {
    const order = { id: Math.max(...orders.map((o) => o.id)) + 1, created: new Date().toISOString().slice(0, 10), ...checked(await body(req)) };
    orders.push(order);
    return send(res, 201, order);
  }
  if (one) {
    const order = orders.find((o) => o.id === Number(one[1]));
    if (!order) throw new Refused(404, `no order ${one[1]}`);
    if (req.method === "GET") return send(res, 200, order);
    if (req.method === "PATCH") {
      const { status } = await body(req);
      if (!STATUSES.includes(status)) throw new Refused(400, `status must be one of ${STATUSES.join(", ")}`);
      order.status = status;
      return send(res, 200, order);
    }
  }
  throw new Refused(404, "no such address");
}

async function file(res, path) {
  const name = normalize(path === "/" ? "/index.html" : path);
  if (name.includes("..")) throw new Refused(404, "no such file");
  try {
    const bytes = await readFile(join(root, name));
    res.writeHead(200, { "content-type": TYPES[extname(name)] ?? "application/octet-stream", "cache-control": "no-store" });
    res.end(bytes);
  } catch {
    throw new Refused(404, "no such file");
  }
}

createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  let said = "";
  try {
    if (url.pathname.startsWith("/api/")) await api(req, res, url.pathname, url.searchParams);
    else await file(res, url.pathname);
  } catch (error) {
    const status = error instanceof Refused ? error.status : 500;
    said = " " + error.message;
    send(res, status, { error: error.message });
  }
  console.log(`${req.method} ${url.pathname}${url.search} ${res.statusCode}${said}`);
}).listen(port, () => console.log(`Northwind Orders on http://localhost:${port}`));

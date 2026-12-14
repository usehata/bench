// The orders the server starts with. An order placed without an account has no customer.
const item = (name, qty, price) => ({ name, qty, price });

export const seed = [
  { id: 1001, customer: { name: "Ada Brooks", email: "ada.brooks@example.com" }, status: "shipped", created: "2026-11-02", items: [item("Kestrel 40 Backpack", 1, 184.5), item("Trail Socks", 3, 12.0)] },
  { id: 1002, customer: { name: "Tomasz Wieczorek", email: "tomasz@wieczorek.example" }, status: "pending", created: "2026-11-03", items: [item("Summit Stove", 1, 79.9)] },
  { id: 1003, customer: null, status: "paid", created: "2026-11-03", items: [item("Headlamp 300", 2, 34.25)] },
  { id: 1004, customer: { name: "Priya Raman", email: "priya.raman@example.com" }, status: "shipped", created: "2026-11-05", items: [item("Down Jacket", 1, 249.0), item("Merino Beanie", 1, 28.0)] },
  { id: 1005, customer: { name: "Bartholomew Featherstonehaugh-Cholmondeley", email: "bartholomew.featherstonehaugh.cholmondeley@correspondence.longdomain-example.org" }, status: "pending", created: "2026-11-06", items: [item("Expedition-Grade-Four-Season-Mountaineering-Tent-NW-EXP-4S-2026-GREEN", 1, 899.0)] },
  { id: 1006, customer: { name: "Lena Fischer", email: "lena.f@example.com" }, status: "cancelled", created: "2026-11-07", items: [item("Trekking Poles", 1, 64.0)] },
  { id: 1007, customer: { name: "Marcus Lee", email: "marcus.lee@example.com" }, status: "paid", created: "2026-11-08", items: [item("Water Filter", 2, 39.5), item("Dry Bag 20L", 1, 22.0)] },
  { id: 1008, customer: null, status: "shipped", created: "2026-11-09", items: [item("Camp Mug", 4, 9.75)] },
  { id: 1009, customer: { name: "Sofia Almeida", email: "sofia.almeida@example.com" }, status: "pending", created: "2026-11-10", items: [item("Sleeping Bag -5", 1, 159.0)] },
  { id: 1010, customer: { name: "Jonas Berg", email: "jonas.berg@example.com" }, status: "paid", created: "2026-11-11", items: [item("Climbing Rope 60m", 1, 189.0), item("Carabiner Set", 2, 31.5)] },
  { id: 1011, customer: { name: "Mei Tanaka", email: "mei.tanaka@example.com" }, status: "cancelled", created: "2026-11-12", items: [item("Rain Shell", 1, 139.0)] },
  { id: 1012, customer: { name: "Omar Haddad", email: "omar.haddad@example.com" }, status: "pending", created: "2026-11-13", items: [item("Gaiters", 1, 44.0), item("Trail Map Set", 1, 18.5)] },
  { id: 1013, customer: { name: "Clara Novak", email: "clara.novak@example.com" }, status: "paid", created: "2026-11-14", items: [item("Bivy Sack", 1, 119.0)] },
  { id: 1014, customer: { name: "Ivan Petrov", email: "ivan.petrov@example.com" }, status: "pending", created: "2026-11-15", items: [item("Ice Axe", 1, 129.0), item("Crampons", 1, 164.0)] },
  { id: 1015, customer: { name: "Hannah Scott", email: "hannah.scott@example.com" }, status: "paid", created: "2026-11-16", items: [item("Approach Shoes", 1, 134.0)] },
  { id: 1016, customer: { name: "Diego Ruiz", email: "diego.ruiz@example.com" }, status: "pending", created: "2026-11-17", items: [item("Chalk Bag", 2, 16.0), item("Belay Device", 1, 27.5)] },
  { id: 1017, customer: { name: "Yuki Sato", email: "yuki.sato@example.com" }, status: "paid", created: "2026-11-18", items: [item("Thermal Base Layer", 2, 54.0)] },
  { id: 1018, customer: { name: "Nora Jensen", email: "nora.jensen@example.com" }, status: "pending", created: "2026-11-19", items: [item("Camp Chair", 2, 48.0)] },
];

export const STATUSES = ["pending", "paid", "shipped", "cancelled"];

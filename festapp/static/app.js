const $ = (id) => document.getElementById(id);
const money = (rupees) => `₹${rupees}`;
let lastOrder = null;
let key = null; // one key per price shown, so pressing Pay again cannot pay twice

async function call(path, body) {
  const options = body ? { method: "POST", body: JSON.stringify(body) } : {};
  const response = await fetch(path, options);
  return { ok: response.ok, data: await response.json() };
}

async function showBalance() {
  const { data } = await call(`/api/accounts/${$("buyer").value}`);
  $("balance").textContent = money(data.balance);
}

function choice() {
  return { event: $("event").value, quantity: Number($("quantity").value) };
}

function clearOffer() {
  key = null;
  $("offer").hidden = true;
  $("pay").disabled = true;
  $("refund").hidden = true;
  $("message").textContent = "";
}

$("quote").onclick = async () => {
  clearOffer();
  const { ok, data } = await call("/api/quotes", choice());
  if (!ok) {
    $("message").textContent = `Cannot price this: ${data.error}`;
    return;
  }
  $("total").textContent = money(data.total);
  $("fee").textContent = money(data.fee);
  $("seats").textContent = data.seats_left;
  $("offer").hidden = false;
  $("pay").disabled = false;
  key = crypto.randomUUID();
};

$("pay").onclick = async () => {
  $("pay").disabled = true;
  const { ok, data } = await call("/api/orders",
    { buyer: $("buyer").value, ...choice(), idempotency_key: key });
  $("message").textContent = ok ? `Booked ${data.id}` : `Could not buy: ${data.error}`;
  if (ok) {
    lastOrder = data.id;
    $("refund").hidden = false;
  }
  await showBalance();
};

$("refund").onclick = async () => {
  const { ok, data } = await call(`/api/orders/${lastOrder}/refund`, {});
  $("message").textContent = ok ? `Refunded ${data.id}` : `Could not refund: ${data.error}`;
  await showBalance();
};

for (const id of ["buyer", "event", "quantity"]) {
  $(id).onchange = () => { clearOffer(); showBalance(); };
}

(async () => {
  const { data } = await call("/api/events");
  $("event").innerHTML = data.events.map((e) => `<option>${e.name}</option>`).join("");
  await showBalance();
})();

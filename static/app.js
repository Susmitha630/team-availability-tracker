// `members` only changes after the server confirms. Everything on screen is
// drawn from it, so the cards and the count can never disagree.
let members = [];
const pending = new Set(); // ids with a request in flight

const grid = document.getElementById("grid");
const countEl = document.getElementById("count");
const toastEl = document.getElementById("toast");
let toastTimer;

function showError(message) {
  toastEl.textContent = message;
  toastEl.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (toastEl.hidden = true), 4000);
}

function render() {
  const available = members.filter((m) => m.available).length;
  countEl.innerHTML = `<strong>${available}</strong> of ${members.length} available`;

  grid.replaceChildren(...members.map(buildCard));
  grid.setAttribute("aria-busy", "false");
}

function buildCard(m) {
  const li = document.createElement("li");
  li.className = "card" + (m.available ? " available" : "") + (pending.has(m.id) ? " saving" : "");
  li.dataset.id = m.id;

  const info = document.createElement("div");
  const name = document.createElement("p");
  name.className = "name";
  name.textContent = m.name;
  const role = document.createElement("p");
  role.className = "role";
  role.textContent = m.role;
  const status = document.createElement("p");
  status.className = "status";
  status.textContent = m.available ? "Available" : "Not available";
  info.append(name, role, status);

  const label = document.createElement("label");
  label.className = "switch";
  const input = document.createElement("input");
  input.type = "checkbox";
  input.checked = m.available;
  input.disabled = pending.has(m.id);
  input.setAttribute("aria-label", `${m.name} is available`);
  const track = document.createElement("span");
  track.className = "track";
  label.append(input, track);

  // Do not let the browser flip the switch itself. We flip it only after the
  // server confirms, by re-rendering from `members`.
  input.addEventListener("click", (e) => {
    e.preventDefault();
    changeAvailability(m.id, !m.available);
  });

  li.append(info, label);
  return li;
}

async function changeAvailability(id, wanted) {
  if (pending.has(id)) return;
  pending.add(id);
  render(); // shows the saving state, toggle still at its old position

  try {
    const res = await fetch(`/members/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ available: wanted }),
    });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.error || `Server returned ${res.status}`);
    }
    const saved = await res.json();
    members = members.map((m) => (m.id === id ? saved : m)); // confirmed
  } catch (err) {
    showError(`Could not update availability. ${err.message}`);
    // `members` was never changed, so the render below shows the old state.
  } finally {
    pending.delete(id);
    render();
  }
}

async function load() {
  try {
    const res = await fetch("/members");
    if (!res.ok) throw new Error(`Server returned ${res.status}`);
    members = await res.json();
    render();
  } catch (err) {
    countEl.textContent = "";
    grid.setAttribute("aria-busy", "false");
    const box = document.createElement("li");
    box.className = "load-error";
    box.textContent = `Could not load the team. ${err.message}`;
    const retry = document.createElement("button");
    retry.textContent = "Try again";
    retry.addEventListener("click", load);
    box.append(retry);
    grid.replaceChildren(box);
  }
}

load();

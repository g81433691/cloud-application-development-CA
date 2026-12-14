const API = "/scans/";
const form = document.querySelector("#scan-form");
const message = document.querySelector("#message");
const table = document.querySelector("#scans");

function showMessage(text, kind) {
  // kind is "success" or "warning" or "danger" - sets the bootstrap alert colour
  if (!kind) {
    kind = "success";
  }
  message.textContent = text;
  message.className = "alert alert-" + kind;
}

function renderRow(scan) {
  // build one table row for a scan result
  const row = document.createElement("tr");

  // pick the badge colour based on verdict
  let badgeClass = "warning";
  if (scan.verdict === "ok") {
    badgeClass = "success";
  }

  // if version is null/undefined just show empty string
  let version = scan.version;
  if (!version) {
    version = "";
  }

  row.innerHTML =
    "<td>" + scan.id + "</td>" +
    "<td>" + scan.name + "</td>" +
    "<td>" + version + "</td>" +
    '<td><span class="badge text-bg-' + badgeClass + '">' + scan.verdict + "</span></td>" +
    "<td>" + scan.vulns.join(", ") + "</td>" +
    '<td><button class="btn btn-sm btn-outline-danger" data-id="' + scan.id + '">Delete</button></td>';

  return row;
}

async function loadScans() {
  // fetch all scans from the API and redraw the table
  const response = await fetch(API);
  const scans = await response.json();
  // clear the table first
  table.innerHTML = "";
  // add each scan as a new row
  for (let i = 0; i < scans.length; i++) {
    table.appendChild(renderRow(scans[i]));
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  // grab what the user typed in the form
  const name = form.querySelector("#name").value;
  const version = form.querySelector("#version").value;

  let payload = { name: name };
  // only send version if they actually typed something
  if (version) {
    payload.version = version;
  }

  try {
    const response = await fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) {
      // server returned an error like 422 validation failure
      showMessage("Error: " + data.detail, "danger");
      return;
    }
    showMessage(data.name + " -> " + data.verdict, "success");
    form.reset();
    await loadScans();
  } catch (error) {
    // network error or server completely down
    showMessage("Request failed: " + error.message, "danger");
  }
});

table.addEventListener("click", async (event) => {
  // event delegation: one listener on the table instead of one per delete button
  // closest() walks up from what was clicked to find the delete button
  const button = event.target.closest("button[data-id]");
  if (!button) {
    return;
  }
  await fetch(API + button.dataset.id, { method: "DELETE" });
  await loadScans();
});

// load the table when the page first opens
loadScans();

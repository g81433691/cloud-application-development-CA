const API = "/scans/";
const SEARCH = "/search/";
const form = document.querySelector("#scan-form");
const message = document.querySelector("#message");
const table = document.querySelector("#scans");
const submitButton = form.querySelector('button[type="submit"]');
const cancelButton = document.querySelector("#cancel-btn");

let editingId = null;

function showMessage(text, kind) {
  // kind is "success" or "warning" or "danger" - sets the bootstrap alert colour
  if (!kind) {
    kind = "success";
  }
  message.textContent = text;
  message.className = "alert alert-" + kind;
}

function badgeClassFor(verdict) {
  // red for real problems, green for clean, grey for "we don't know"
  if (verdict === "ok") {
    return "success";
  } else if (verdict === "vulnerable") {
    return "danger";
  } else if (verdict === "typosquat") {
    return "warning";
  } else {
    return "secondary";
  }
}

function makeCell(text) {
  // textContent escapes < > & for us, so a package name can't inject HTML
  const td = document.createElement("td");
  td.textContent = text;
  return td;
}

function renderRow(scan) {
  // build one table row for a scan result
  const row = document.createElement("tr");

  row.appendChild(makeCell(scan.id));
  row.appendChild(makeCell(scan.name));

  // if version is null/undefined just show empty string
  let version = scan.version;
  if (!version) {
    version = "";
  }
  row.appendChild(makeCell(version));

  const verdictCell = document.createElement("td");
  const badge = document.createElement("span");
  badge.className = "badge text-bg-" + badgeClassFor(scan.verdict);
  badge.textContent = scan.verdict;
  verdictCell.appendChild(badge);
  row.appendChild(verdictCell);

  row.appendChild(makeCell(scan.vulns.join(", ")));

  const buttonCell = document.createElement("td");
  buttonCell.className = "text-nowrap";
  
  const editButton = document.createElement("button");
  editButton.className = "btn btn-sm btn-outline-primary me-2";
  editButton.dataset.edit = scan.id;
  editButton.textContent = "Edit";
  buttonCell.appendChild(editButton);
  
  const deleteButton = document.createElement("button");
  deleteButton.className = "btn btn-sm btn-outline-danger";
  deleteButton.dataset.id = scan.id;
  deleteButton.textContent = "Delete";
  buttonCell.appendChild(deleteButton);
  
  row.appendChild(buttonCell);

  return row;
}

function renderEmpty() {
  // show a message when there are no scans
  const row = document.createElement("tr");
  const cell = document.createElement("td");
  cell.colSpan = 6;
  cell.className = "text-center text-secondary py-4";
  cell.textContent = 'No scans yet - try "requests" above.';
  row.appendChild(cell);
  table.appendChild(row);
}

async function loadScans(url) {
  // fetch scans from the API and redraw the table
  if (!url) {
    url = API;
  }
  const response = await fetch(url);
  const scans = await response.json();
  // clear the table first
  table.innerHTML = "";
  // if empty, show the empty state message
  if (scans.length === 0) {
    renderEmpty();
    return;
  }
  // add each scan as a new row
  for (let i = 0; i < scans.length; i++) {
    table.appendChild(renderRow(scans[i]));
  }
}

function resetForm() {
  // clear the form and reset back to create mode
  form.reset();
  editingId = null;
  submitButton.textContent = "Scan";
  cancelButton.classList.add("d-none");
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

  //to decide whether this is a create or update
  let method = "POST";
  let url = API;
  if (editingId !== null) {
    method = "PUT";
    url = API + editingId;
  }

  try {
    const response = await fetch(url, {
      method: method,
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
    resetForm();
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

// Model output and agent data are only ever added with textContent, never as HTML.
const $ = (id) => document.getElementById(id);
const el = (tag, text, className) => {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
};
const json = (value) => el("pre", JSON.stringify(value, null, 2));

let names = [];
let contextId = null;
let seen = 0;

function showProblem(message) {
  $("problem").textContent = message || "";
  $("problem").hidden = !message;
}

async function loadAgents() {
  const data = await (await fetch("/api/agents")).json();
  $("model").textContent = `Model: ${data.model} (running on this computer)`;
  showProblem(data.problem);
  names = data.cards.map((card) => card.name);
  data.cards.forEach((card, index) => {
    const title = el("h2", card.name);
    const endpoint = card.supportedInterfaces[0];
    const raw = el("details");
    raw.append(el("summary", "Agent Card (JSON)"), json(card));
    $(`agent${index}`).replaceChildren(
      title,
      el("p", card.description),
      el("p", `${endpoint.protocolBinding} ${endpoint.protocolVersion} at ${endpoint.url}`, "muted"),
      el("p", `Skills: ${card.skills.map((skill) => skill.name).join(", ")}`, "muted"),
      raw,
    );
  });
}

function addStep(agent, text, detail) {
  const step = el("div", undefined, agent === names[1] ? "step b" : "step");
  step.append(el("strong", agent), el("span", text));
  if (detail) {
    const more = el("details");
    more.append(el("summary", "details"), json(detail));
    step.append(more);
  }
  $("timeline").append(step);
}

function addWire(event) {
  const entry = el("details");
  const to = names[event.sender === names[0] ? 1 : 0];
  entry.append(
    el("summary", `${event.sender} → ${to}: ${event.request.method} to ${event.url}`),
    el("p", "Request", "muted"), json(event.request),
    el("p", "Response", "muted"), json(event.response),
  );
  $("log").append(entry);
}

async function showDocument() {
  const text = (await (await fetch("/api/document")).json()).text;
  if ($("document").textContent !== text) {
    $("document").textContent = text;
    $("document").scrollTop = $("document").scrollHeight;
  }
}

function handle(event) {
  if (event.type === "status") addStep(event.agent, event.text);
  else if (event.type === "mcp") {
    addStep(event.agent, `Used MCP tool ${event.tool}`, { arguments: event.arguments, result: event.result });
    showDocument();
  }
  else if (event.type === "wire") addWire(event);
  else if (event.type === "result") $("timeline").append(el("div", event.text, "result"));
  else if (event.type === "error") showProblem(event.text);
}

function setRunning(running) {
  $("start").disabled = running;
  $("reset").disabled = running;
}

async function poll() {
  try {
    const asked = seen;
    const data = await (await fetch(`/api/events?after=${asked}`)).json();
    if (data.context_id !== contextId) {          // a new request started
      contextId = data.context_id;
      $("timeline").replaceChildren();
      $("log").replaceChildren();
      seen = 0;
      if (asked !== 0) return;                    // ask again from the beginning
    }
    data.events.forEach(handle);
    seen += data.events.length;
    if (contextId) setRunning(data.running);
  } catch {
    showProblem("Lost contact with the web server. Is the web app still running?");
  } finally {
    setTimeout(poll, 700);
  }
}

async function post(path, body) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) showProblem((await response.json()).error);
  return response.ok;
}

$("form").addEventListener("submit", async (submit) => {
  submit.preventDefault();
  showProblem("");
  $("start").disabled = true;
  if (!(await post("/api/start", { problem: $("request").value }))) $("start").disabled = false;
});

$("reset").addEventListener("click", async () => {
  if (await post("/api/reset", {})) showDocument();
});

loadAgents().then(showDocument).then(poll);

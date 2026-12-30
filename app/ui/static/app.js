// Model output and agent data are only ever added with textContent, never as HTML.
const $ = (selector) => document.querySelector(selector);
const el = (tag, text, className) => {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
};
const pause = (ms) => new Promise((done) => setTimeout(done, ms));

const AGENTS = { "Request agent": "#agent0", "Resolver agent": "#agent1" };
const DOING = {
  create_ticket: "I'm opening a ticket.",
  read_document: "I'm reading the document.",
  read_ticket: "Let me read that ticket.",
  search_knowledge_base: "Searching the help articles...",
  add_resolution: "Writing the fix into the ticket.",
};

let contextId = null;
let seen = 0;

function showProblem(message) {
  $("#problem").textContent = message || "";
  $("#problem").hidden = !message;
}

function say(agent, text, busy = true) {
  const card = $(AGENTS[agent]);
  card.querySelector(".bubble").textContent = text;
  card.classList.toggle("busy", busy);
}

function note(agent, text) {
  const item = el("li", undefined, agent === "Resolver agent" ? "b" : "");
  item.append(el("strong", `${agent}: `), el("span", text));
  $("#timeline").append(item);
}

// Fly an envelope along the A2A link.
async function send(forward, label) {
  const link = $("#link");
  const packet = $("#packet");
  packet.querySelector("span").textContent = label;
  packet.style.background = forward ? "var(--a)" : "var(--b)";
  packet.style.top = forward ? "22px" : "46px";
  $("#linktext").textContent = forward ? "SendMessage" : "Task completed";
  link.classList.add("sending");
  const end = link.clientWidth - packet.offsetWidth;
  const [from, to] = forward ? [0, end] : [end, 0];
  await packet.animate(
    [{ left: `${from}px`, opacity: 1 }, { left: `${to}px`, opacity: 1 }],
    { duration: 1100, easing: "ease-in-out" },
  ).finished;
  link.classList.remove("sending");
}

async function useTool(event) {
  const card = $(AGENTS[event.agent]);
  const tool = card.querySelector(`[data-tool="${event.tool}"]`);
  say(event.agent, DOING[event.tool] || `Using ${event.tool}`);
  tool?.classList.add("calling");
  note(event.agent, `called ${event.tool}`);
  const detail = el("details");
  detail.append(el("summary", "what went in and came out"),
    el("pre", `${JSON.stringify(event.arguments, null, 2)}\n\n${event.result}`));
  $("#timeline").lastChild.append(detail);
  await showDocument();
  await pause(800);
  tool?.classList.replace("calling", "used");
}

function addWire(event) {
  const entry = el("details");
  const to = event.sender === "You" ? "Request agent" : "Resolver agent";
  entry.append(
    el("summary", `${event.sender} → ${to}: ${event.request.method} to ${event.url}`),
    el("pre", `Request\n${JSON.stringify(event.request, null, 2)}`),
    el("pre", `Response\n${JSON.stringify(event.response, null, 2)}`),
  );
  $("#log").append(entry);
}

async function showDocument() {
  const { text } = await (await fetch("/api/document")).json();
  $("#document").textContent = text;
  const tickets = (text.split("## Tickets")[1] || "").split("### ").slice(1);
  const cards = tickets.reverse().map((block) => {
    const [title, ...lines] = block.trim().split("\n");
    const field = (name) => lines.find((line) => line.startsWith(`- ${name}: `))?.slice(name.length + 4) || "";
    const card = el("div", undefined, "ticket");
    card.append(el("strong", title), el("em", field("Status"), field("Status")),
      el("p", field("Resolution") === "(pending)" ? "Waiting for a fix..." : field("Resolution"), "muted"));
    return card;
  });
  $("#tickets").replaceChildren(...(cards.length ? cards : [el("p", "No tickets yet.", "muted")]));
}

async function play(event) {
  if (event.type === "status") {
    say(event.agent, event.text);
    note(event.agent, event.text);
    await pause(500);
  } else if (event.type === "mcp") {
    await useTool(event);
  } else if (event.type === "handoff") {
    say("Request agent", `Resolver, please fix ${event.ticket}.`);
    await send(true, event.ticket);
    say("Request agent", "Waiting for the resolver...");
    say("Resolver agent", `Got ${event.ticket}.`);
  } else if (event.type === "wire") {
    addWire(event);
    if (event.sender === "Request agent") {   // the resolver's answer has arrived
      say("Resolver agent", "Done. Sending it back.", false);
      await send(false, "resolution");
      say("Request agent", "I have the answer for you.");
    }
  } else if (event.type === "result") {
    $("#answer p").textContent = event.text;
    $("#answer").hidden = false;
  } else if (event.type === "error") {
    showProblem(event.text);
  } else if (event.type === "done") {
    document.querySelectorAll(".agent").forEach((card) => card.classList.remove("busy"));
    $("#linktext").textContent = "idle";
    await showDocument();
  }
}

function clearStage() {
  $("#timeline").replaceChildren();
  $("#log").replaceChildren();
  $("#answer").hidden = true;
  document.querySelectorAll(".tools li").forEach((tool) => tool.classList.remove("used", "calling"));
  say("Request agent", "Waiting for your problem", false);
  say("Resolver agent", "Waiting for a ticket", false);
}

async function poll() {
  try {
    const asked = seen;
    const data = await (await fetch(`/api/events?after=${asked}`)).json();
    if (data.context_id !== contextId) {          // a new request started
      contextId = data.context_id;
      seen = 0;
      clearStage();
      if (contextId) {
        say("Request agent", "Got your problem.");
        note("Request agent", "received your request over A2A");
      }
      if (asked !== 0) return;                    // ask again from the beginning
    }
    seen += data.events.length;
    for (const event of data.events) await play(event);  // one at a time, so it can be followed
    $("#start").disabled = $("#reset").disabled = data.running;
  } catch {
    showProblem("Lost contact with the web server. Is the web app still running?");
  } finally {
    setTimeout(poll, 500);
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

async function loadAgents() {
  const data = await (await fetch("/api/agents")).json();
  $("#model").textContent = `${data.model} · runs locally`;
  showProblem(data.problem);
  data.cards.forEach((card, index) => {
    $(`#agent${index} h2`).textContent = card.name;
    $(`#agent${index} pre`).textContent = JSON.stringify(card, null, 2);
  });
}

$("#form").addEventListener("submit", async (submit) => {
  submit.preventDefault();
  showProblem("");
  $("#start").disabled = true;
  if (!(await post("/api/start", { problem: $("#request").value }))) $("#start").disabled = false;
});
$("#ideas").addEventListener("click", (click) => {
  if (click.target.tagName === "BUTTON") $("#request").value = click.target.textContent;
});
$("#reset").addEventListener("click", async () => {
  if (await post("/api/reset", {})) showDocument();
});

loadAgents().then(showDocument).then(poll);

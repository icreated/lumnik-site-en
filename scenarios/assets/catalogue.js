// The catalogue's finder: a trade, a software, a kind of problem, an edition, words. Every choice is in the
// address, so a list can be sent and the browser's Back returns to it. Without this script the page lists
// every scenario.
const KEYS = ["trade", "system", "problem", "edition", "q"];

/** Words alone, lower case, no accent: « l'ERP », « Réception » are found by « erp », « reception ». */
export const normal = (text) => " " + text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase()
  .replace(/[^\p{L}\p{N}]+/gu, " ").trim();

/** Whether a card answers every choice made; a choice left empty asks nothing. */
export function matches(card, state) {
  return (!state.trade || card.trades.includes(state.trade))
    && (!state.system || card.systems.includes(state.system))
    && (!state.problem || card.problem === state.problem)
    && (!state.edition || card.edition === state.edition)
    // From the start of a word: « sap » does not find « disappear ».
    && normal(state.q || "").split(" ").every((word) => card.text.includes(" " + word));
}

/** The choices an address carries; an unknown value is dropped, and #reparer is the older address of a problem. */
export function readState(search, hash, known) {
  const params = new URLSearchParams(search), state = { all: params.has("all") };
  for (const key of KEYS) {
    const value = (params.get(key) || "").trim();
    state[key] = key === "q" || known[key].includes(value) ? value : "";
  }
  const anchor = hash.replace(/^#/, "");
  if (!state.problem && known.problem.includes(anchor)) state.problem = anchor;
  return state;
}

export function writeState(state) {
  const params = new URLSearchParams();
  for (const key of KEYS) if ((state[key] || "").trim()) params.set(key, state[key].trim());
  if (state.all && !params.size) params.set("all", "1");
  return params.size ? "?" + params : "";
}

export const chosen = (state) => KEYS.some((key) => (state[key] || "").trim());

function start() {
  const main = document.querySelector("main.catalogue"), form = main.querySelector(".finder");
  const title = main.querySelector(".results-title"), none = main.querySelector(".none");
  const more = main.querySelector(".show-all"), clear = main.querySelector(".clear");
  const trades = [...form.querySelectorAll("[data-trade]")];
  const values = (name) => [...form.elements[name].options].map((o) => o.value).filter(Boolean);
  const labels = Object.fromEntries([...trades.map((b) => [b.dataset.trade, b.dataset.label]),
    ...[...form.elements.system.options].map((o) => [o.value, o.textContent])]);
  const known = { trade: trades.map((b) => b.dataset.trade), system: values("system"),
    problem: values("problem"), edition: ["open", "pro"] };
  const cards = [...main.querySelectorAll(".card")].map((node) => {
    const list = (name) => (node.dataset[name] || "").split(" ").filter(Boolean);
    const places = [...list("trades"), ...list("systems")];
    return { node, trades: list("trades"), systems: list("systems"), problem: node.dataset.problem,
      edition: node.dataset.edition, featured: "featured" in node.dataset,
      text: normal(node.textContent + " " + places.map((key) => labels[key]).join(" ")) };
  });
  const state = readState(location.search, location.hash, known);

  function render() {
    const filtered = chosen(state), found = cards.filter((c) => matches(c, state));
    const shown = filtered || state.all ? found : cards.filter((c) => c.featured);
    for (const card of cards) card.node.hidden = !shown.includes(card);
    for (const button of trades) {
      const count = cards.filter((c) => matches(c, { ...state, trade: button.dataset.trade })).length;
      const on = state.trade === button.dataset.trade;
      button.querySelector(".n").textContent = count;
      button.setAttribute("aria-pressed", String(on));
      button.disabled = !count && !on;
    }
    title.textContent = !filtered && !state.all ? title.dataset.start
      : (shown.length === 1 ? title.dataset.one : title.dataset.many.replace("{n}", shown.length));
    none.hidden = shown.length > 0;
    more.hidden = filtered || state.all;
    clear.hidden = !filtered && !state.all;
    form.elements.q.value = form.elements.q === document.activeElement ? form.elements.q.value : state.q;
    form.elements.system.value = state.system;
    form.elements.problem.value = state.problem;
    form.elements.edition.value = state.edition;
  }
  function set(change) {
    Object.assign(state, change);
    history.replaceState(null, "", location.pathname + writeState(state));
    render();
  }
  // On a phone the list starts below the screen: a choice made brings its answer into view.
  function choose(change) {
    set(change);
    if (title.getBoundingClientRect().top > window.innerHeight - 120) title.scrollIntoView();
  }
  trades.forEach((b) => b.addEventListener("click", () =>
    choose({ trade: state.trade === b.dataset.trade ? "" : b.dataset.trade })));
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    form.elements.q.blur();                 // the phone's keyboard leaves the screen to the list
    choose({});
  });
  form.elements.q.addEventListener("input", (event) => set({ q: event.target.value }));
  for (const name of ["system", "problem"])
    form.elements[name].addEventListener("change", (event) => choose({ [name]: event.target.value }));
  form.querySelectorAll("[name=edition]").forEach((r) =>
    r.addEventListener("change", () => choose({ edition: r.value })));
  more.addEventListener("click", () => set({ all: true }));
  clear.addEventListener("click", () => {
    form.elements.q.value = "";
    set({ trade: "", system: "", problem: "", edition: "", q: "", all: false });
  });
  render();
  form.hidden = false;
  main.classList.add("ready");
}

if (typeof document !== "undefined") start();

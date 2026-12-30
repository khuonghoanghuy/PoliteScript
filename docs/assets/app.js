(() => {
  const root = document.documentElement;
  const themeButton = document.getElementById("theme-toggle");
  const savedTheme = localStorage.getItem("politescript-theme");
  if (savedTheme === "light") root.classList.add("light");
  themeButton?.addEventListener("click", () => {
    root.classList.toggle("light");
    localStorage.setItem("politescript-theme", root.classList.contains("light") ? "light" : "dark");
  });

  const search = document.getElementById("api-search");
  const cards = [...document.querySelectorAll(".api-card")];
  const empty = document.getElementById("api-empty");
  search?.addEventListener("input", () => {
    const query = search.value.trim().toLowerCase();
    let visible = 0;
    cards.forEach(card => {
      const match = !query || (card.textContent + " " + (card.dataset.search || "")).toLowerCase().includes(query);
      card.hidden = !match;
      if (match) visible++;
    });
    document.querySelectorAll(".api-group").forEach(group => {
      group.hidden = !group.querySelector(".api-card:not([hidden])");
    });
    empty.hidden = visible !== 0;
  });

  document.querySelectorAll(".hero-code .copy-button").forEach(button => {
    button.addEventListener("click", async () => {
      const code = button.closest(".hero-code")?.querySelector("pre")?.innerText || "";
      try {
        await navigator.clipboard.writeText(code);
        button.textContent = "Copied!";
        setTimeout(() => button.textContent = "Copy", 1400);
      } catch {
        button.textContent = "Copy unavailable";
        setTimeout(() => button.textContent = "Copy", 1400);
      }
    });
  });

  
  const exampleCode = document.getElementById("example-code");
  const exampleMeta = document.getElementById("example-meta");
  const exampleCopy = document.getElementById("example-copy");
  const exampleCards = [...document.querySelectorAll(".example-pick")];
  const exampleFiles = {
    hello_world: "hello_world.polite",
    math_tools: "math_tools.polite",
    control_flow: "control_flow.polite",
    greetings: "greetings.polite",
    text_tools: "text_tools.polite",
    read_note: "read_note.polite",
    native_addon: "native_addon.polite"
  };
  let currentExampleSource = "";
  let exampleRequest = 0;

  const escapeHtml = value => value.replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);

  function highlightPolite(source) {
    const keywords = new Set([
      "PleaseLet", "PleaseSet", "PleasePrint", "PleaseIf", "PleaseIfElse",
      "PleaseElse", "PleaseEnd", "PleaseFor", "PleaseWhile", "PleaseSwitch",
      "PleaseCreateFunction", "PleaseReturn", "PleasePrivate", "PleaseBreak",
      "PleaseContinue", "And", "Or", "Not", "then"
    ]);
    const types = new Set(["ShouldInt", "ShouldFloat", "ShouldString", "ShouldDynamic"]);
    const builtins = new Set([
      "Add", "Sub", "Mul", "Div", "Mod", "Pow", "Abs", "Floor", "Ceil",
      "Round", "Sign", "Min", "Max", "Clamp", "Lerp", "RandInt", "RandFloat",
      "Pi", "E", "HelloWorld", "Len", "Upper", "Lower", "Env", "FileExists",
      "ReadFile", "WriteFile", "IsSafe", "UnwrapSafe", "SafeError",
      "ToSafeInt", "ToSafeFloat", "ToSafeString", "PleaseJSONParse", "PleaseJSONStringify"
    ]);
    const pattern = /#[^\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b|==|!=|<=|>=|[+\-*/%=<>]/g;
    return source.replace(pattern, token => {
      let kind = "";
      if (token.startsWith("#")) kind = "comment";
      else if (token.startsWith('"') || token.startsWith("'")) kind = "string";
      else if (/^\d/.test(token)) kind = "number";
      else if (token === "Case") kind = "case";
      else if (keywords.has(token)) kind = "keyword";
      else if (types.has(token)) kind = "type";
      else if (builtins.has(token)) kind = "builtin";
      else if (/^(==|!=|<=|>=|[+\-*/%=<>])$/.test(token)) kind = "operator";
      return kind ? '<span class="token-' + kind + '">' + escapeHtml(token) + '</span>' : escapeHtml(token);
    });
  }

  async function showExample(name) {
    const filename = exampleFiles[name];
    if (!filename || !exampleCode) return;
    const request = ++exampleRequest;
    currentExampleSource = "";
    exampleCode.textContent = "Loading " + filename + "…";
    if (exampleMeta) exampleMeta.textContent = filename;
    exampleCards.forEach(card => {
      const selected = card.dataset.example === name;
      card.classList.toggle("active", selected);
      card.setAttribute("aria-pressed", String(selected));
    });
    try {
      const response = await fetch("examples/" + filename);
      if (!response.ok) throw new Error("HTTP " + response.status);
      const source = await response.text();
      if (request !== exampleRequest) return;
      currentExampleSource = source;
      exampleCode.innerHTML = highlightPolite(source);
    } catch (error) {
      if (request !== exampleRequest) return;
      currentExampleSource = "";
      exampleCode.textContent = "Could not load this example. Please refresh the page.";
      if (exampleMeta) exampleMeta.textContent = "Preview unavailable";
    }
  }

  exampleCards.forEach(card => card.addEventListener("click", () => showExample(card.dataset.example)));
  exampleCopy?.addEventListener("click", async () => {
    if (!currentExampleSource) return;
    try {
      await navigator.clipboard.writeText(currentExampleSource);
      exampleCopy.textContent = "Copied!";
    } catch {
      exampleCopy.textContent = "Copy unavailable";
    }
    setTimeout(() => exampleCopy.textContent = "Copy code", 1400);
  });
  if (exampleCards.length) showExample(exampleCards[0].dataset.example);


  const links = [...document.querySelectorAll(".side-link")];
  const sections = links.map(link => document.querySelector(link.getAttribute("href"))).filter(Boolean);
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        links.forEach(link => link.classList.toggle("active", link.getAttribute("href") === "#" + entry.target.id));
      });
    }, { rootMargin: "-20% 0px -70% 0px" });
    sections.forEach(section => observer.observe(section));
  }
})();

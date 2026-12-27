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

  document.querySelectorAll(".copy-button").forEach(button => {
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

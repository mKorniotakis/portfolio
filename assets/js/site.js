// Small, dependency-free interactions for the portfolio page.
(() => {
  const root = document.documentElement;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Dark mode toggle (the saved choice is applied in <head> before paint).
  document.getElementById("theme-toggle")?.addEventListener("click", () => {
    const dark = root.classList.toggle("dark");
    localStorage.setItem("theme", dark ? "dark" : "light");
  });

  // Mobile sidebar.
  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("sidebar-backdrop");
  const menuButton = document.getElementById("menu-toggle");
  const setMenu = (open) => {
    if (!sidebar) return;
    sidebar.classList.toggle("-translate-x-full", !open);
    backdrop.classList.toggle("hidden", !open);
    menuButton.setAttribute("aria-expanded", String(open));
    menuButton.querySelector("i").className = open ? "bi bi-x-lg" : "bi bi-list";
  };
  menuButton?.addEventListener("click", () => setMenu(sidebar.classList.contains("-translate-x-full")));
  backdrop?.addEventListener("click", () => setMenu(false));
  sidebar?.querySelectorAll("nav a").forEach((a) => a.addEventListener("click", () => setMenu(false)));
  document.addEventListener("keydown", (e) => e.key === "Escape" && setMenu(false));

  // Highlight the nav link of the section in view.
  const links = new Map([...document.querySelectorAll(".nav-link")].map((a) => [a.getAttribute("href").slice(1), a]));
  const spy = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        links.forEach((a) => a.classList.remove("is-active"));
        links.get(entry.target.id)?.classList.add("is-active");
      });
    },
    { rootMargin: "-45% 0px -50% 0px" }
  );
  links.forEach((_, id) => {
    const section = document.getElementById(id);
    if (section) spy.observe(section);
  });

  // Fade sections in as they scroll into view.
  const revealer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          revealer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.1 }
  );
  document.querySelectorAll(".reveal").forEach((el) => revealer.observe(el));

  // Typing animation in the hero.
  const typed = document.getElementById("typed");
  const items = (typed?.dataset.items || "").split("|").filter(Boolean);
  if (typed && items.length > 1 && !reducedMotion) {
    let item = 0;
    let chars = items[0].length;
    let deleting = true;
    const tick = () => {
      const word = items[item];
      chars += deleting ? -1 : 1;
      typed.textContent = word.slice(0, chars);
      let delay = deleting ? 45 : 90;
      if (!deleting && chars === word.length) {
        deleting = true;
        delay = 1800;
      } else if (deleting && chars === 0) {
        deleting = false;
        item = (item + 1) % items.length;
        delay = 300;
      }
      setTimeout(tick, delay);
    };
    setTimeout(tick, 1800);
  }
})();

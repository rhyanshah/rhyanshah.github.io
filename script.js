{
  // nav: hairline border once the page scrolls
  const nav = document.querySelector(".nav");
  const onScroll = () => nav && nav.classList.toggle("stuck", scrollY > 6);
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // mobile menu
  const menu = document.querySelector(".menu");
  if (menu) {
    menu.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      menu.setAttribute("aria-expanded", open);
    });
    nav.querySelectorAll(".links a").forEach(a => a.addEventListener("click", () => {
      nav.classList.remove("open");
      menu.setAttribute("aria-expanded", "false");
    }));
  }

  // gentle fade-up as sections enter (added by script, so content shows without it)
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches && "IntersectionObserver" in window) {
    const els = document.querySelectorAll(".st, .hd, .feature, .about, .tile, .era, .timeline li, .split, .focus, .steps, .xp, .facts, .overview, .gallery, .life-words, .life-photos, dl.skills, .lcard, .honors, .pager, .h-head, .h-card, .h-xp, .h-life, .h-about");
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    els.forEach(el => {
      if (el.getBoundingClientRect().top < innerHeight) return;   // already on screen: leave as is
      el.classList.add("reveal");
      io.observe(el);
    });
  }

  // lightbox: click any photo marked .zoom; arrows move within its section
  const lb = document.createElement("div");
  lb.className = "lb";
  lb.innerHTML = '<button class="x" aria-label="Close">&times;</button><button class="l" aria-label="Previous">&#8249;</button><img alt=""><button class="r" aria-label="Next">&#8250;</button>';
  document.body.appendChild(lb);
  const big = lb.querySelector("img");
  let set = [], i = 0;

  const show = n => {
    i = (n + set.length) % set.length;
    big.src = set[i].currentSrc || set[i].src;
    big.alt = set[i].alt;
  };
  const close = () => { lb.classList.remove("open"); document.body.style.overflow = ""; };

  document.addEventListener("click", ev => {
    const t = ev.target.closest("img.zoom");
    if (!t) return;
    const group = t.closest(".gallery, .mosaic, section") || document;
    set = [...group.querySelectorAll("img.zoom")];
    show(set.indexOf(t));
    lb.classList.add("open");
    document.body.style.overflow = "hidden";
  });
  lb.querySelector(".x").onclick = close;
  lb.querySelector(".l").onclick = () => show(i - 1);
  lb.querySelector(".r").onclick = () => show(i + 1);
  lb.addEventListener("click", ev => { if (ev.target === lb) close(); });
  addEventListener("keydown", ev => {
    if (!lb.classList.contains("open")) return;
    if (ev.key === "Escape") close();
    if (ev.key === "ArrowLeft") show(i - 1);
    if (ev.key === "ArrowRight") show(i + 1);
  });

  // only one video plays at a time
  document.addEventListener("play", ev => {
    document.querySelectorAll("video").forEach(v => { if (v !== ev.target) v.pause(); });
  }, true);
}

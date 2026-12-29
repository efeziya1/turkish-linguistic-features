// Left menu without a scrollbar of its own. A menu that fits the screen stays in place. A longer one
// moves with the page until its last item is visible, then stays there (styles: extra.css).
(function () {
  const menu = document.querySelector(".md-sidebar--primary");
  const header = document.querySelector(".md-header");
  if (!menu || !header) return;
  const GAP = 8; // space between the header and the first visible item
  const place = () => {
    let hidden = Math.max(0, header.offsetHeight + menu.offsetHeight - window.innerHeight);
    if (hidden > 0) {
      // the header never cuts an item in half: the menu starts at a whole item
      const start = menu.getBoundingClientRect().top;
      const tops = [...menu.querySelectorAll(".md-nav__link")]
        .filter((link) => link.offsetHeight)
        .map((link) => link.getBoundingClientRect().top - start - GAP);
      hidden = tops.find((top) => top >= hidden) ?? hidden;
    }
    menu.style.setProperty("--menu-top", `${header.offsetHeight - hidden}px`);
  };
  new ResizeObserver(place).observe(menu);
  window.addEventListener("resize", place);
  place();
})();

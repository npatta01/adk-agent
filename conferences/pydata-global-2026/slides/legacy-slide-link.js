(() => {
  const link = document.querySelector("[data-legacy-slide]");
  const aliases = JSON.parse(link.dataset.aliases ?? "{}");
  const requested = location.hash.slice(1);
  const slide = Object.hasOwn(aliases, requested) ? aliases[requested] : requested;

  const supportingSlides = [
    "part4-invocation", "part4-judge-input", "part4-judge-verdict", "part4-cases",
    "part4-recovery", "part4-judge-check", "part4-result-states", "part4-results",
  ];
  const walkthrough = link.dataset.walkthrough;
  const href = walkthrough && supportingSlides.includes(slide) ? walkthrough : link.href;
  const target = new URL(href, location.href);
  target.search = location.search;
  if (slide) target.hash = slide;
  location.replace(target);
})();

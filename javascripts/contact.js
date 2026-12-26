// Builds mailto links at runtime so the address isn't a plain mailto in the HTML.
function arrivebcnContact() {
  document.querySelectorAll("a.contact-mail").forEach(function (a) {
    var addr = a.dataset.u + "@" + a.dataset.d;
    a.href = "mailto:" + addr;
    if (!a.dataset.keep) a.textContent = addr;
  });
}
if (window.document$) { document$.subscribe(arrivebcnContact); } else { document.addEventListener("DOMContentLoaded", arrivebcnContact); }

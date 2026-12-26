// "Was this page helpful?" on guide pages. Each answer is counted as an anonymous
// GoatCounter event (no cookies, no personal data). One answer per page per browser.
function arrivebcnFeedback() {
  document.querySelectorAll(".helpful").forEach(function (box) {
    var key = "abcn-fb:" + location.pathname;
    var thanks = box.querySelector(".helpful-thanks");
    var btns = box.querySelector(".helpful-btns");
    function done(a) {
      btns.hidden = true;
      thanks.textContent = thanks.dataset[a];
      thanks.hidden = false;
    }
    var prev = null;
    try { prev = localStorage.getItem(key); } catch (e) {}
    if (prev) { done(prev); return; }
    btns.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        var a = b.dataset.a;
        try {
          if (window.goatcounter && window.goatcounter.count) {
            window.goatcounter.count({
              path: "helpful-" + a + location.pathname,
              title: "Helpful: " + a + " (" + box.dataset.lang + ")",
              event: true
            });
          }
        } catch (e) {}
        try { localStorage.setItem(key, a); } catch (e) {}
        done(a);
      });
    });
  });
}
if (window.document$) { document$.subscribe(arrivebcnFeedback); } else { document.addEventListener("DOMContentLoaded", arrivebcnFeedback); }

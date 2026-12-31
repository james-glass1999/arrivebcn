/* ArriveBCN 90/180-day calculator. Runs in the browser only; nothing is sent or stored. */
(function () {
  "use strict";
  var DAY = 86400000;
  var T = {
    en: {
      entry: "Entered", exit: "Left (or expected to leave)", remove: "Remove",
      used: function (n, d) { return "<strong>" + n + " of 90 days</strong> used in the 180 days up to " + d + "."; },
      left: function (n) { return n > 0 ? "You have <strong>" + n + " days</strong> left on that date." : "You have <strong>no days</strong> left on that date."; },
      over: function (n) { return "That is <strong>" + n + " days over</strong> the limit. Get advice before travelling."; },
      until: function (d, n) { return "If you enter that day, you can stay until <strong>" + d + "</strong> (" + n + " days)."; },
      noEntry: function (d) { return "You can't enter that day without going over 90 days. The earliest you can enter is <strong>" + d + "</strong>."; },
      bad: "Check your dates: each trip needs both dates, and you can't leave before you enter.",
      none: "Add at least one trip, or leave the list empty to start from zero."
    },
    es: {
      entry: "Entrada", exit: "Salida (o salida prevista)", remove: "Quitar",
      used: function (n, d) { return "<strong>" + n + " de 90 días</strong> usados en los 180 días hasta el " + d + "."; },
      left: function (n) { return n > 0 ? "Te quedan <strong>" + n + " días</strong> en esa fecha." : "No te queda <strong>ningún día</strong> en esa fecha."; },
      over: function (n) { return "Te pasas del límite por <strong>" + n + " días</strong>. Pide asesoramiento antes de viajar."; },
      until: function (d, n) { return "Si entras ese día, puedes quedarte hasta el <strong>" + d + "</strong> (" + n + " días)."; },
      noEntry: function (d) { return "No puedes entrar ese día sin pasarte de 90 días. Lo antes que puedes entrar es el <strong>" + d + "</strong>."; },
      bad: "Revisa las fechas: cada viaje necesita las dos fechas y la salida no puede ser anterior a la entrada.",
      none: "Añade al menos un viaje, o deja la lista vacía para empezar de cero."
    }
  };

  function toDay(v) { if (!v) return null; var p = v.split("-"); return Math.round(Date.UTC(+p[0], +p[1] - 1, +p[2]) / DAY); }
  function fmt(n, lang) {
    return new Date(n * DAY).toLocaleDateString(lang === "es" ? "es-ES" : "en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  }
  function countWindow(set, d) { var c = 0; for (var i = d - 179; i <= d; i++) if (set[i]) c++; return c; }

  // Exported for tests.
  function compute(trips, check) {
    var set = {};
    for (var t = 0; t < trips.length; t++) for (var d = trips[t][0]; d <= trips[t][1]; d++) set[d] = 1;
    var used = countWindow(set, check);
    var res = { used: used, left: Math.max(0, 90 - used), over: Math.max(0, used - 90) };
    // Planned entry on `check`: how long could you stay from that day?
    var s2 = Object.assign({}, set), d2 = check, stay = 0;
    while (stay < 400) { s2[d2] = 1; if (countWindow(s2, d2) > 90) break; stay++; d2++; }
    if (stay > 0) { res.lastDay = check + stay - 1; res.stay = stay; }
    else {
      var e = check + 1;
      while (e < check + 400) { var s3 = Object.assign({}, set); s3[e] = 1; if (countWindow(s3, e) <= 90) break; e++; }
      res.earliest = e;
    }
    return res;
  }
  if (typeof module !== "undefined") { module.exports = { compute: compute, toDay: toDay }; return; }

  function init() {
    var root = document.getElementById("abcn-stay");
    if (!root || root.dataset.ready) return;
    root.dataset.ready = "1";
    var lang = (root.dataset.lang || document.documentElement.lang || "en").slice(0, 2) === "es" ? "es" : "en";
    var L = T[lang], list = root.querySelector(".abcn-stay__trips"), out = root.querySelector(".abcn-stay__result");
    var check = root.querySelector("#abcn-stay-check");
    check.value = new Date().toISOString().slice(0, 10);

    function addRow(a, b) {
      var row = document.createElement("div");
      row.className = "abcn-stay__row";
      row.innerHTML = '<label>' + L.entry + '<input type="date" class="in"></label>' +
        '<label>' + L.exit + '<input type="date" class="out"></label>' +
        '<button type="button" class="abcn-stay__rm" aria-label="' + L.remove + '">×</button>';
      if (a) row.querySelector(".in").value = a;
      if (b) row.querySelector(".out").value = b;
      row.querySelector(".abcn-stay__rm").onclick = function () { row.remove(); run(); };
      row.addEventListener("change", run);
      list.appendChild(row);
    }
    function run() {
      var trips = [], bad = false;
      list.querySelectorAll(".abcn-stay__row").forEach(function (r) {
        var a = toDay(r.querySelector(".in").value), b = toDay(r.querySelector(".out").value);
        if (a === null && b === null) return;
        if (a === null || b === null || b < a) { bad = true; return; }
        trips.push([a, b]);
      });
      var c = toDay(check.value);
      if (bad || c === null) { out.innerHTML = "<p>" + L.bad + "</p>"; out.className = "abcn-stay__result warn"; return; }
      var r = compute(trips, c), html = "<p>" + L.used(r.used, fmt(c, lang)) + " " + (r.over ? L.over(r.over) : L.left(r.left)) + "</p>";
      html += "<p>" + (r.stay ? L.until(fmt(r.lastDay, lang), r.stay) : L.noEntry(fmt(r.earliest, lang))) + "</p>";
      out.innerHTML = html;
      out.className = "abcn-stay__result" + (r.over || !r.stay ? " warn" : "");
    }
    root.querySelector(".abcn-stay__add").onclick = function () { addRow(); };
    check.addEventListener("change", run);
    addRow(); addRow();
    run();
  }
  if (window.document$ && window.document$.subscribe) window.document$.subscribe(init);
  else document.addEventListener("DOMContentLoaded", init);
})();

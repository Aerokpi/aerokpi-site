(function () {
  "use strict";
  document.body.classList.add("js");

  function currentUtmQuery() {
    var params = new URLSearchParams(window.location.search);
    var keep = [];
    params.forEach(function (value, key) {
      if (key.toLowerCase().indexOf("utm_") === 0 && value) {
        keep.push(encodeURIComponent(key) + "=" + encodeURIComponent(value));
      }
    });
    return keep.join("&");
  }

  function withUtm(url) {
    var extra = currentUtmQuery();
    if (!extra) return url;
    return url + (url.indexOf("?") === -1 ? "?" : "&") + extra;
  }

  document.querySelectorAll("a.buy-link").forEach(function (link) {
    var base = link.getAttribute("href");
    if (base) link.setAttribute("href", withUtm(base));
  });

  var search = document.getElementById("catalog-search");
  var chips = document.querySelectorAll(".chip");
  var cards = document.querySelectorAll(".catalog-section .catalog-card");
  var sections = document.querySelectorAll(".catalog-section");
  var count = document.getElementById("catalog-count");
  if (!search || !cards.length) return;

  var active = "all";

  function apply() {
    var q = (search.value || "").trim().toLowerCase();
    var shown = 0;
    cards.forEach(function (card) {
      var catOk = active === "all" || card.getAttribute("data-category") === active;
      var text = card.getAttribute("data-search") || "";
      var textOk = !q || text.indexOf(q) !== -1;
      var on = catOk && textOk;
      card.hidden = !on;
      if (on) shown += 1;
    });
    sections.forEach(function (section) {
      var visible = section.querySelectorAll(".catalog-card:not([hidden])").length;
      section.hidden = visible === 0;
    });
    if (count) count.textContent = "Showing " + shown + " template" + (shown === 1 ? "" : "s");
  }

  search.addEventListener("input", apply);
  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      active = chip.getAttribute("data-filter") || "all";
      chips.forEach(function (c) { c.classList.toggle("is-active", c === chip); });
      apply();
    });
  });
})();

(function () {
  "use strict";
  var form = document.getElementById("brief-form");
  if (!form) return;

  var preview = document.getElementById("brief-preview");
  var mail = document.getElementById("brief-mailto");
  var copyBtn = document.getElementById("brief-copy");
  var status = document.getElementById("brief-status");

  function val(id) {
    var el = document.getElementById(id);
    return el ? String(el.value || "").trim() : "";
  }

  function buildBrief() {
    var topic = val("brief-topic") || "General inquiry";
    var team = val("brief-team") || "Not specified";
    var goal = val("brief-goal") || "Not specified";
    var name = val("brief-name");
    var company = val("brief-company");
    var lines = [
      "Hello Matt,",
      "",
      "I would like to discuss a project with AeroKPI.",
      "",
      "Topic / package: " + topic,
      "Team size: " + team,
      "Goal: " + goal
    ];
    if (name) lines.push("Name: " + name);
    if (company) lines.push("Company: " + company);
    lines.push("", "Thank you.");
    return lines.join("\n");
  }

  function mailtoHref(body) {
    var subject = "AeroKPI project brief: " + (val("brief-topic") || "General inquiry");
    return "mailto:mclark@aerokpi.com?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
  }

  function refresh() {
    var body = buildBrief();
    preview.textContent = body;
    mail.setAttribute("href", mailtoHref(body));
  }

  var params = new URLSearchParams(window.location.search);
  var pkg = params.get("package");
  var topic = document.getElementById("brief-topic");
  if (topic && pkg) {
    var map = {
      kpi: "KPI Dashboard & Scorecard Overhaul — $500",
      planning: "Production Planning & Scheduling System — $750",
      spc: "SPC & Supplier Quality System Build — $1,200"
    };
    if (map[pkg]) topic.value = map[pkg];
  }

  form.addEventListener("input", refresh);
  form.addEventListener("change", refresh);
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    refresh();
    window.location.href = mail.getAttribute("href");
  });

  copyBtn.addEventListener("click", function () {
    var body = buildBrief();
    refresh();
    function done(ok) {
      status.textContent = ok ? "Brief copied. Paste it into an email to mclark@aerokpi.com." : "Copy failed. Select the brief text and copy it manually.";
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(body).then(function () { done(true); }).catch(function () { done(false); });
    } else {
      done(false);
    }
  });

  refresh();
})();

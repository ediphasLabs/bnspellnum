// Tabs (with a remembered language), copy buttons, and the playground.
(function () {
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
  };

  function selectTab(group, key) {
    group.querySelectorAll(".tablist button").forEach(function (b) {
      var on = b.dataset.key === key;
      b.setAttribute("aria-selected", on ? "true" : "false");
      b.tabIndex = on ? 0 : -1;
    });
    group.querySelectorAll(".panel").forEach(function (p) { p.hidden = p.dataset.key !== key; });
  }
  var tabGroups = document.querySelectorAll(".tabs");
  var saved = store.get("bnspellnum.lang");
  tabGroups.forEach(function (g) {
    var keys = Array.prototype.map.call(g.querySelectorAll(".tablist button"), function (b) { return b.dataset.key; });
    selectTab(g, keys.indexOf(saved) >= 0 ? saved : keys[0]);
    g.querySelector(".tablist").addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) return;
      store.set("bnspellnum.lang", b.dataset.key);
      tabGroups.forEach(function (other) {
        if (other.querySelector('.tablist button[data-key="' + b.dataset.key + '"]')) selectTab(other, b.dataset.key);
      });
    });
  });

  function addCopy(box, getText) {
    var btn = document.createElement("button");
    btn.className = "copy"; btn.type = "button"; btn.textContent = "Copy";
    btn.addEventListener("click", function () {
      var text = getText();
      if (text == null) return;
      (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(function () {
        btn.textContent = "Copied"; setTimeout(function () { btn.textContent = "Copy"; }, 1200);
      }, function () { btn.textContent = "Select & copy"; });
    });
    box.appendChild(btn);
  }
  document.querySelectorAll(".code").forEach(function (box) {
    addCopy(box, function () { return box.querySelector("pre").innerText.replace(/\n$/, ""); });
  });

  // Playground
  if (!window.bnspellnum || !document.getElementById("w-in")) return;
  var b = window.bnspellnum;
  var $ = function (id) { return document.getElementById(id); };
  function show(id, fn) {
    var box = $(id), span = box.querySelector("span");
    try { span.textContent = fn(); box.classList.remove("err"); }
    catch (e) { span.textContent = e.message; box.classList.add("err"); }
  }
  function render() {
    show("w-out", function () {
      return b.words($("w-in").value, { style: $("w-style").value, negativeStyle: $("w-minus").checked ? "colloquial" : "formal" });
    });
    show("c-out", function () { return b.currency($("c-in").value, { style: $("c-style").value, cheque: $("c-cheque").checked }); });
    show("y-out", function () { return b.year($("y-in").value, { mode: $("y-mode").value }); });
    show("d-out", function () {
      var y = $("d-year").value.trim();
      return b.date($("d-day").value, $("d-month").value, { year: y === "" ? undefined : y, style: $("d-style").value });
    });
    show("o-out", function () { return b.ordinal($("o-in").value, { short: $("o-short").checked }); });
    show("g-out", function () { return $("g-dir").value === "bn" ? b.toBnDigits($("g-in").value) : b.toEnDigits($("g-in").value); });
  }
  document.querySelectorAll(".play input, .play select").forEach(function (el) {
    el.addEventListener("input", render);
    el.addEventListener("change", render);
  });
  document.querySelectorAll(".play .out").forEach(function (box) {
    addCopy(box, function () { return box.classList.contains("err") ? null : box.querySelector("span").textContent; });
  });
  render();
})();

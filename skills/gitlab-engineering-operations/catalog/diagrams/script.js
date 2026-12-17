/* geolab workflow diagram — shared graph renderer */
(function () {
  function renderGraph(id, data) {
    var el = document.getElementById(id);
    if (!el || !data) return;
    var pad = 56, top = 40, bottom = 34, left = 110, right = 24;
    var width = el.clientWidth || 640;
    var height = 270;
    var lanes = data.branches || [];
    var commits = data.commits || [];
    var merges = data.merges || [];

    var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("width", "100%");
    svg.setAttribute("height", String(height));
    svg.setAttribute("viewBox", "0 0 " + width + " " + height);
    svg.style.display = "block";
    svg.style.background = "#fbfdff";

    var defs = document.createElementNS("http://www.w3.org/2000/svg", "defs");
    var marker = document.createElementNS("http://www.w3.org/2000/svg", "marker");
    marker.setAttribute("id", "arrow");
    marker.setAttribute("markerWidth", "10");
    marker.setAttribute("markerHeight", "10");
    marker.setAttribute("refX", "8");
    marker.setAttribute("refY", "3");
    marker.setAttribute("orient", "auto");
    var path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", "M0,0 L0,6 L6,3 z");
    path.setAttribute("fill", "#9fb0c8");
    marker.appendChild(path);
    defs.appendChild(marker);
    svg.appendChild(defs);

    // lane lines
    lanes.forEach(function (b) {
      var y = b.y * 46 + top;
      var line = document.createElementNS("http://www.w3.org/2000/svg", "line");
      line.setAttribute("x1", left);
      line.setAttribute("x2", width - right);
      line.setAttribute("y1", y);
      line.setAttribute("y2", y);
      line.setAttribute("stroke", "#d7deea");
      line.setAttribute("stroke-width", "2");
      svg.appendChild(line);

      var label = document.createElementNS("http://www.w3.org/2000/svg", "text");
      label.setAttribute("x", 10);
      label.setAttribute("y", y + 5);
      label.setAttribute("font-size", "12");
      label.setAttribute("fill", "#596579");
      label.setAttribute("font-weight", "600");
      label.textContent = b.name;
      svg.appendChild(label);
    });

    // merge lines first (behind commits)
    merges.forEach(function (m) {
      var from = lanes.find(function (b) { return b.id === m.from; });
      var to = lanes.find(function (b) { return b.id === m.to; });
      if (!from || !to) return;
      var y1 = from.y * 46 + top;
      var y2 = to.y * 46 + top;
      var x = left + m.x * (width - left - right);
      var line = document.createElementNS("http://www.w3.org/2000/svg", "path");
      var d = "M " + x + " " + y1 + " Q " + (x + 40) + " " + ((y1 + y2) / 2) + " " + x + " " + y2;
      line.setAttribute("d", d);
      line.setAttribute("stroke", "#9fb0c8");
      line.setAttribute("stroke-width", "2");
      line.setAttribute("fill", "none");
      line.setAttribute("marker-end", "url(#arrow)");
      svg.appendChild(line);
    });

    // commits
    commits.forEach(function (c) {
      var branch = lanes.find(function (b) { return b.id === c.branch; });
      if (!branch) return;
      var x = left + c.x * (width - left - right);
      var y = branch.y * 46 + top;
      var color = branch.color || "#3559c7";

      var circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      circle.setAttribute("cx", x);
      circle.setAttribute("cy", y);
      circle.setAttribute("r", "7");
      circle.setAttribute("fill", "#fff");
      circle.setAttribute("stroke", color);
      circle.setAttribute("stroke-width", "2.5");
      svg.appendChild(circle);

      if (c.label) {
        var t = document.createElementNS("http://www.w3.org/2000/svg", "text");
        t.setAttribute("x", x);
        t.setAttribute("y", y - 14);
        t.setAttribute("text-anchor", "middle");
        t.setAttribute("font-size", "11.5");
        t.setAttribute("fill", "#172033");
        t.setAttribute("font-weight", "600");
        t.textContent = c.label;
        svg.appendChild(t);
      }

      if (c.tag) {
        var tag = document.createElementNS("http://www.w3.org/2000/svg", "text");
        tag.setAttribute("x", x);
        tag.setAttribute("y", y + 20);
        tag.setAttribute("text-anchor", "middle");
        tag.setAttribute("font-size", "10.5");
        tag.setAttribute("fill", "#176b45");
        tag.setAttribute("font-weight", "700");
        tag.textContent = c.tag;
        svg.appendChild(tag);
      }
    });

    el.innerHTML = "";
    el.appendChild(svg);
  }

  window.renderGraph = renderGraph;

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-graph]").forEach(function (el) {
      try {
        var data = JSON.parse(el.getAttribute("data-graph"));
        renderGraph(el.id, data);
      } catch (e) { /* ignore */ }
    });
  });
})();
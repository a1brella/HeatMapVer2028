const $ = (s) => document.querySelector(s),
  fmt = (n) => n.toLocaleString("pt-BR"),
  title = (s) =>
    s.toLowerCase().replace(/(^|[ -])\p{L}/gu, (x) => x.toUpperCase()),
  fold = (s) => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
function icon(k) {
  return (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">' +
    icons[k]
      .map(
        ([t, a]) =>
          "<" +
          t +
          " " +
          Object.entries(a)
            .map(([k, v]) => k + '="' + v + '"')
            .join(" ") +
          "/>",
      )
      .join("") +
    "</svg>"
  );
}
document
  .querySelectorAll("i")
  .forEach((i) => (i.outerHTML = icon(i.textContent)));
const map = L.map("map", {
    zoomControl: false,
    preferCanvas: true,
    zoomSnap: 0.25,
  }).setView([-7.21563, -39.30915], 13),
  group = L.layerGroup().addTo(map);
let tiles,
  data,
  cities,
  mode = "urna",
  rows,
  mapRows,
  inspecting = false,
  rank,
  request = 0;
function styleMap(light) {
  document.body.dataset.theme = light ? "light" : "dark";
  theme.innerHTML = icon(light ? "moon" : "sun");
  tiles?.remove();
  tiles = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution:
      '<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>',
  }).addTo(map);
}
styleMap(localStorage.theme ? localStorage.theme === "light" : false);
theme.onclick = () => {
  styleMap(document.body.dataset.theme === "dark");
  localStorage.theme = document.body.dataset.theme;
  if (rows) {
    drawLocator();
    draw();
  }
};
const pos = (c) => [c.lat, c.lon],
  valid = (c) =>
    Number.isFinite(c.lat) && Number.isFinite(c.lon) && c.lat !== 0;
function resetView(all = false) {
  let points = rows.filter(valid).map(pos);
  if ((district.value || zone.value) && boundaryFeatures().length) {
    const bounds = L.geoJSON(boundaryFeatures()).getBounds();
    if (bounds.isValid()) return map.fitBounds(bounds, padding());
  }
  if (!points.length) return map.setView(data.center, 13);
  if (!all && !district.value && points.length > 20) {
    const distance = (p) => map.distance(p, data.center);
    points.sort((a, b) => distance(a) - distance(b));
    points = points.slice(0, Math.ceil(points.length * 0.8));
  }
  map.fitBounds(points, padding());
}
const canvas = L.DomUtil.create(
  "canvas",
  "leaflet-zoom-hide",
  map.getPanes().overlayPane,
);
canvas.style.pointerEvents = "none";
const namesLayer = L.DomUtil.create(
  "canvas",
  "leaflet-zoom-hide",
  map.getPanes().markerPane,
);
namesLayer.style.pointerEvents = "none";
const colors = [
  "#3942d5",
  "#128cff",
  "#0be3bc",
  "#ffef54",
  "#ff7d21",
  "#ff293d",
];
const inset = () =>
  innerWidth >= 900 && !$("#filtersPanel").inert
    ? $("aside").getBoundingClientRect().right
    : 0;
const padding = () => ({
  paddingTopLeft: [inset() + 25, innerWidth >= 900 ? 85 : 150],
  paddingBottomRight: [55, innerWidth >= 900 ? 110 : 132],
  maxZoom: 16,
  animate: false,
});
let frame;
radius.oninput = softness.oninput = () => {
  cancelAnimationFrame(frame);
  frame = requestAnimationFrame(heat);
};
const labelHits = [];
const urnaPalette = [
  "#2563eb",
  "#e11d48",
  "#16a34a",
  "#d97706",
  "#9333ea",
  "#0891b2",
  "#db2777",
  "#65a30d",
  "#ea580c",
  "#4f46e5",
];
const urnaOtherColor = "#64748b";
function filteredRecords(c) {
  let list = records(c);
  if (key === "24") {
    if (party.value) list = list.filter((r) => partyOf(r) === party.value);
    if (candidate.value)
      list = list.filter((r) => String(r[0]) === candidate.value);
  }
  return list;
}
function computeUrnaState() {
  if (voting.hidden) return { byLoc: new Map(), legend: [], total: 0 };
  const byLoc = new Map();
  const counts = new Map();
  const labelsMap = new Map();
  for (const c of mapRows) {
    const list = filteredRecords(c);
    if (!list.length) continue;
    const total = list.reduce((s, r) => s + r[2], 0);
    const [num, name, votes] = list[0];
    if (!votes) continue;
    const k = String(num);
    byLoc.set(c, { num: k, name, votes, total, top3: list.slice(0, 3) });
    counts.set(k, (counts.get(k) || 0) + 1);
    if (!labelsMap.has(k)) labelsMap.set(k, name);
  }
  const ranked = [...counts.entries()].sort((a, b) => b[1] - a[1]);
  const colorMap = new Map();
  const legend = [];
  ranked.forEach(([num, cnt], i) => {
    const col = i < urnaPalette.length ? urnaPalette[i] : urnaOtherColor;
    colorMap.set(num, col);
    if (i < 6)
      legend.push({
        num,
        cnt,
        col,
        name: labelsMap.get(num) || num,
      });
  });
  for (const info of byLoc.values())
    info.color = colorMap.get(info.num) || urnaOtherColor;
  return { byLoc, legend, total: byLoc.size };
}
let urnaState = { byLoc: new Map(), legend: [], total: 0 };
function urnaLabels(ctx, w, h) {
  const taken = [];
  const bounds = $("#map").getBoundingClientRect();
  const avoid = ["footer", "nav", "#controls", "#resetArea", ".identity"]
    .map((selector) => $(selector).getBoundingClientRect())
    .filter((rect) => rect.width);
  const items = mapRows
    .filter(valid)
    .map((c) => ({ c, info: urnaState.byLoc.get(c) }))
    .filter((it) => it.info)
    .sort((a, b) => b.info.votes - a.info.votes);
  ctx.font = "700 11.5px DM Sans, sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  const topLimit = document.body.classList.contains("full")
    ? 34
    : innerWidth >= 900
      ? 55
      : 145;
  for (const { c, info } of items) {
    const { x, y } = map.latLngToContainerPoint(pos(c));
    const text = info.num;
    const pw = Math.max(26, ctx.measureText(text).width + 12),
      ph = 20,
      hw = pw / 2 + 2,
      hh = ph / 2 + 2;
    if (
      avoid.some(
        (rect) =>
          x + bounds.left + hw > rect.left &&
          x + bounds.left - hw < rect.right &&
          y + bounds.top + hh > rect.top &&
          y + bounds.top - hh < rect.bottom,
      ) ||
      x < inset() + hw + 4 ||
      x > w - hw - 8 ||
      y < topLimit + hh ||
      y > h - hh - 8 ||
      taken.some(([ax, ay, ahw]) => Math.abs(ax - x) < ahw + hw && Math.abs(ay - y) < ph + 4)
    )
      continue;
    taken.push([x, y, hw]);
    ctx.beginPath();
    ctx.roundRect(x - pw / 2, y - ph / 2, pw, ph, 10);
    ctx.fillStyle = info.color;
    ctx.fill();
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = "#ffffffeb";
    ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y + 0.5);
  }
}
function labels(ctx, w, h) {
  labelHits.length = 0;
  if (mode === "urna") return urnaLabels(ctx, w, h);
  const taken = [];
  ctx.font = "680 13px DM Sans, sans-serif";
  ctx.textAlign = "center";
  ctx.lineJoin = "round";
  const bounds = $("#map").getBoundingClientRect();
  const avoid = ["footer", "nav", "#controls", "#resetArea", ".identity"]
    .map((selector) => $(selector).getBoundingClientRect())
    .filter((rect) => rect.width);
  const order = isBlocHeat()
    ? Object.entries(Object.groupBy(mapRows, (c) => c.b)).sort(
        (a, b) => sum(b[1], "value") - sum(a[1], "value"),
      )
    : rank;
  for (const [name] of order) {
    const list = mapRows.filter((c) => c.b === name && valid(c));
    if (!list.length) continue;
    const center = L.latLngBounds(list.map(pos)).getCenter();
    const { x, y } = map.latLngToContainerPoint(
      pos(
        list.sort(
          (a, b) => map.distance(center, pos(a)) - map.distance(center, pos(b)),
        )[0],
      ),
    );
    const result =
      key === "compare" && ["areas", "margin"].includes(mode)
        ? winner(mapRows.filter((c) => c.b === name))
        : "";
    const text = display(name),
      size = Math.max(ctx.measureText(text).width, result ? 78 : 0) / 2 + 10;
    if (
      avoid.some(
        (rect) =>
          x + bounds.left + size > rect.left &&
          x + bounds.left - size < rect.right &&
          y + bounds.top + 15 > rect.top &&
          y + bounds.top - 30 < rect.bottom,
      ) ||
      x < inset() + size ||
      x > w - size - 8 ||
      y <
        (document.body.classList.contains("full")
          ? 40
          : innerWidth >= 900
            ? 55
            : 145) ||
      y > h - 65 ||
      taken.some(
        ([a, b, l]) => Math.abs(a - x) < l + size && Math.abs(b - y) < 48,
      )
    )
      continue;
    taken.push([x, y, size]);
    labelHits.push({ x, y, size, name });
    ctx.lineWidth = 3.5;
    const light = document.body.dataset.theme === "light";
    ctx.strokeStyle = light ? "#fffffff5" : "#11141ce8";
    ctx.shadowColor = light ? "#ffffffb0" : "#05091499";
    ctx.shadowBlur = 4;
    ctx.strokeText(text, x, y - 11);
    ctx.shadowBlur = 0;
    ctx.fillStyle = light ? "#181920" : "white";
    ctx.fillText(text, x, y - 11);
    if (result) {
      ctx.save();
      ctx.font = "550 11px DM Sans, sans-serif";
      ctx.strokeText(result, x, y + 5);
      ctx.fillText(result, x, y + 5);
      ctx.restore();
    }
  }
}
function focusedFilter() {
  return inspecting ? "" : district.value;
}
function boundaryFeatures() {
  const names = new Set(mapRows.map((c) => c.b));
  return data.territorios_bairros.features.filter(
    (f) =>
      f.geometry &&
      names.has(
        f.properties.bairro_puro || f.properties.nome.replace(/^Bairro /, ""),
      ),
  );
}
function outline() {
  const features = boundaryFeatures();
  if (!features.length) return;
  const ctx = canvas.getContext("2d", { willReadFrequently: true }),
    path = new Path2D(),
    outside = new Path2D();
  for (const f of features) {
    const g = f.geometry;
    for (const rings of g.type === "Polygon"
      ? [g.coordinates]
      : g.coordinates) {
      for (const ring of rings) {
        ring.forEach(([lon, lat], i) => {
          const { x, y } = map.latLngToContainerPoint([lat, lon]);
          if (i) path.lineTo(x, y);
          else path.moveTo(x, y);
        });
        path.closePath();
      }
    }
  }
  outside.rect(0, 0, canvas.width, canvas.height);
  outside.addPath(path);
  ctx.save();
  if (focusedFilter() || zone.value) {
    ctx.clip(outside, "evenodd");
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const light = document.body.dataset.theme === "light";
    ctx.fillStyle = light
      ? focusedFilter() || zone.value
        ? "#f7f8fbe0"
        : "#f4f6f88a"
      : focusedFilter() || zone.value
        ? "#060c1ac9"
        : "#080d1859";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
  }
  ctx.restore();
  const light = document.body.dataset.theme === "light";
  ctx.strokeStyle = light
    ? mode === "heat"
      ? "#43495855"
      : "#43495899"
    : focusedFilter()
      ? "#fff"
      : zone.value
        ? "#fffc"
        : mode === "heat"
          ? "#ffffff34"
          : "#ffffff60";
  ctx.lineWidth = focusedFilter() ? 2.5 : 1;
  ctx.stroke(path);
}
filterToggle.onclick = () => {
  filterTray.hidden = !filterTray.hidden;
  filterToggle.setAttribute("aria-expanded", String(!filterTray.hidden));
};
let heatSide = "value";
const sideNames = {
  left: "Esquerda",
  middle: "Centro",
  right: "Direita",
  value: "Todos",
};
const heatPalettes = {
  left: ["#ffafc6", "#ff5682", "#fa154f", "#d80036"],
  middle: ["#ffedaa", "#ffce52", "#ffb000", "#ef9000"],
  right: ["#a4deff", "#539fff", "#2170ff", "#104ee9"],
};
const isBlocHeat = () => key === "compare" && mode === "heat";
const amountKey = () => (isBlocHeat() ? heatSide : "value");
const heatColors = () => heatPalettes[amountKey()] || colors;
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
let blendFrame = 0;
const rasters = new Map();
let switchingSide = false;
function copyLayer(source) {
  const layer = document.createElement("canvas");
  layer.width = source.width;
  layer.height = source.height;
  layer.getContext("2d").drawImage(source, 0, 0);
  return layer;
}
// Blend premultiplied pixels so transparent edges keep their opacity.
function blendLayers(before, after) {
  const ctx = canvas.getContext("2d");
  const start = performance.now();
  function paint(now) {
    const t = Math.min(1, Math.max(0, (now - start) / 460));
    const mix = t * t * (3 - 2 * t);
    ctx.save();
    ctx.globalCompositeOperation = "copy";
    ctx.globalAlpha = 1 - mix;
    ctx.drawImage(before, 0, 0);
    ctx.globalCompositeOperation = "lighter";
    ctx.globalAlpha = mix;
    ctx.drawImage(after, 0, 0);
    ctx.restore();
    if (t < 1) blendFrame = requestAnimationFrame(paint);
    else blendFrame = 0;
  }
  paint(start);
}
for (const b of heatChoice.children)
  b.onclick = () => {
    if (b.dataset.side === heatSide) return;
    cancelAnimationFrame(frame);
    switchingSide = true;
    heatSide = b.dataset.side;
    try {
      update();
    } finally {
      switchingSide = false;
    }
    if (!reducedMotion.matches) {
      headline.getAnimations().forEach((a) => a.cancel());
      headline.animate(
        [
          { opacity: 0.55, transform: "translateY(3px)" },
          { opacity: 1, transform: "none" },
        ],
        { duration: 300, easing: "cubic-bezier(.2,.7,.2,1)" },
      );
    }
  };
function heat() {
  cancelAnimationFrame(blendFrame);
  if (!switchingSide || !isBlocHeat()) {
    rasters.clear();
    renderHeat();
    return;
  }
  // A second click continues from the frame currently visible.
  const before = copyLayer(canvas);
  let after = rasters.get(heatSide);
  if (!after) {
    renderHeat();
    after = copyLayer(canvas);
    if (canvas.width * canvas.height <= 3000000) rasters.set(heatSide, after);
  }
  if (reducedMotion.matches) {
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(after, 0, 0);
  } else blendLayers(before, after);
}
function renderHeat() {
  const { x: w, y: h } = map.getSize();
  canvas.width = w;
  canvas.height = h;
  if (!mapRows) return;
  L.DomUtil.setPosition(canvas, map.containerPointToLayerPoint([0, 0]));
  L.DomUtil.setPosition(namesLayer, map.containerPointToLayerPoint([0, 0]));
  refreshLabels();
  if (mode !== "heat") {
    outline();
    return;
  }
  const selectedField = amountKey();
  const ctx = canvas.getContext("2d", { willReadFrequently: true }),
    field = new Float32Array(w * h),
    reference = amountKey() === "value" ? field : new Float32Array(w * h),
    r = Math.min(
      2 * Math.max(w, h),
      Math.max(
        2,
        radius.value /
          map.distance(
            map.containerPointToLatLng([0, 0]),
            map.containerPointToLatLng([1, 0]),
          ),
      ),
    ),
    max = Math.max(1, ...mapRows.map((c) => c.value));
  blurValue.textContent = softness.value + "%";
  meters.textContent = radius.value + " m";
  let peak = 0;
  for (const c of mapRows.filter(valid)) {
    const { x, y } = map.latLngToContainerPoint(pos(c));
    if (!c.value) continue;
    for (
      let j = Math.max(0, Math.floor(y - r));
      j <= Math.min(h - 1, y + r);
      j++
    )
      for (
        let i = Math.max(0, Math.floor(x - r));
        i <= Math.min(w - 1, x + r);
        i++
      ) {
        const d = 1 - ((i - x) ** 2 + (j - y) ** 2) / (r * r);
        if (d > 0) {
          const index = j * w + i,
            weight = d ** 4 / max;
          reference[index] += c.value * weight;
          if (field !== reference) field[index] += c[selectedField] * weight;
          peak = Math.max(peak, reference[index]);
        }
      }
  }
  if (!peak) return outline();
  const g = ctx.createLinearGradient(0, 0, 256, 0);
  heatColors().forEach((v, i, p) => g.addColorStop(i / (p.length - 1), v));
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 1);
  const palette = ctx.getImageData(0, 0, 256, 1).data,
    img = ctx.createImageData(w, h);
  field.forEach((v, i) => {
    if (!v) return;
    const t = Math.min(1, Math.pow(v / peak, 0.49)),
      p = Math.floor(t * 255) * 4;
    img.data.set(palette.subarray(p, p + 3), 4 * i);
    img.data[4 * i + 3] = Math.min(236, 700 * t);
  });
  ctx.putImageData(img, 0, 0);
  const sigma = Number(softness.value) * Math.min(0.22, r / 650);
  if (sigma) {
    const source = document.createElement("canvas");
    source.width = w;
    source.height = h;
    source.getContext("2d").drawImage(canvas, 0, 0);
    ctx.clearRect(0, 0, w, h);
    ctx.save();
    ctx.filter = "blur(" + sigma + "px)";
    ctx.drawImage(source, 0, 0);
    ctx.restore();
  }
  outline();
}
map.on("moveend", heat);
function refreshLabels() {
  if (!mapRows) return;
  const { x: w, y: h } = map.getSize();
  const ratio = Math.min(2, window.devicePixelRatio || 1);
  namesLayer.style.width = w + "px";
  namesLayer.style.height = h + "px";
  namesLayer.width = Math.round(w * ratio);
  namesLayer.height = Math.round(h * ratio);
  const ctx = namesLayer.getContext("2d");
  ctx.scale(ratio, ratio);
  labels(ctx, w, h);
}
const layoutObserver = new ResizeObserver(() => {
  document
    .querySelector("article")
    .style.setProperty("--legendHeight", $("footer").offsetHeight + "px");
  refreshLabels();
});
layoutObserver.observe($("footer"));
layoutObserver.observe($("#controls"));
document.fonts.ready.then(refreshLabels);
const sum = (arr, key) => arr.reduce((s, c) => s + c[key], 0),
  unit = () => ({ el: "eleitores", sec: "seções" })[key] || "votos";
function popup(name, arr) {
  const div = document.createElement("div");
  if (key === "compare") {
    div.textContent = isBlocHeat()
      ? name +
        " · " +
        sideNames[heatSide] +
        " · " +
        fmt(sum(arr, heatSide)) +
        " votos"
      : name + " · " + winner(arr) + " — " + balance(arr);
    return div;
  }
  div.textContent = name + " · " + fmt(sum(arr, "value")) + " " + unit();
  return div;
}
const swatches = [
  ["#ffc1d0", "#cf093f"],
  ["#ffe5a9", "#e38b00"],
  ["#b6dcff", "#114fe1"],
];
function lead(arr) {
  const counts = ["left", "middle", "right"].map((k) => sum(arr, k)),
    total = counts.reduce((a, b) => a + b, 0);
  const [first, second] = [...counts].sort((a, b) => b - a);
  const index = counts.indexOf(first),
    diff = total ? (100 * (first - second)) / total : 0;
  const pp =
    diff > 0 && diff < 0.05
      ? "<0,1"
      : diff.toLocaleString("pt-BR", {
          minimumFractionDigits: 1,
          maximumFractionDigits: 1,
        });
  return {
    diff,
    index,
    pp,
    name: !total
      ? "Sem votos"
      : !diff
        ? "Empate"
        : ["Esquerda", "Centro", "Direita"][index],
    share: total ? (100 * first) / total : 0,
  };
}
function shade(arr) {
  const { index, diff } = lead(arr);
  if (!diff) return "#92969f";
  const [a, b] = swatches[index],
    t = Math.min(1, diff / 30);
  return (
    "rgb(" +
    [1, 3, 5]
      .map((i) =>
        Math.round(
          parseInt(a.slice(i, i + 2), 16) * (1 - t) +
            parseInt(b.slice(i, i + 2), 16) * t,
        ),
      )
      .join(",") +
    ")"
  );
}
function winner(arr) {
  if (mode === "margin") {
    const result = lead(arr);
    return result.name + (result.diff ? " +" + result.pp + " p.p." : "");
  }

  const counts = ["left", "middle", "right"].map((k) => sum(arr, k)),
    top = Math.max(...counts);
  if (!top) return "Sem votos";
  if (counts.filter((v) => v === top).length > 1) return "Empate";
  return (
    ["Esquerda", "Centro", "Direita"][counts.indexOf(top)] +
    " " +
    ((100 * top) / sum(arr, "value")).toLocaleString("pt-BR", {
      maximumFractionDigits: 1,
    }) +
    "%"
  );
}
function blocColor(arr) {
  const counts = ["left", "middle", "right"].map((k) => sum(arr, k)),
    highest = Math.max(...counts);
  return counts.filter((n) => n === highest).length > 1
    ? "#ccc"
    : ["#e22456", "#ffb020", "#2461e7"][counts.indexOf(highest)];
}
function draw() {
  group.clearLayers();
  map.closePopup();
  heat();
  const msg = $("output");
  const isUrna = mode === "urna" && !voting.hidden;
  if (isUrna) urnaState = computeUrnaState();
  heatChoice.hidden = !isBlocHeat();
  adjust.hidden = mode !== "heat";
  document.body.classList.toggle("blocHeat", isBlocHeat());
  document.body.classList.toggle("urnaMode", isUrna);
  for (const b of heatChoice.children)
    b.setAttribute("aria-pressed", String(heatSide === b.dataset.side));
  heatChoice.style.setProperty(
    "--index",
    [...heatChoice.children].findIndex((b) => b.dataset.side === heatSide),
  );
  msg.hidden = true;
  const warn = (s) => {
    msg.textContent = s;
    msg.hidden = false;
  };

  const compare = key === "compare" && ["areas", "margin"].includes(mode);
  document.body.classList.toggle("comparing", compare);
  $("#context").textContent = compare
    ? office.selectedOptions[0].text +
      " · 20" +
      metric.value +
      "   /   Bloco mais votado"
    : isUrna
      ? office.selectedOptions[0].text +
        " · 20" +
        metric.value +
        "   /   Nº de urna mais votado"
      : "";

  radiusLabel.hidden = softLabel.hidden = mode !== "heat";
  ramp.hidden = mode !== "margin";
  if (!ramp.hidden)
    ramp.innerHTML =
      '<div class="axis"><span>0</span><span>10</span><span>20</span><span>30+ p.p.</span></div>' +
      swatches
        .map(
          ([a, b]) =>
            '<u style="background:linear-gradient(90deg,' +
            a +
            "," +
            b +
            ')"></u>',
        )
        .join("");

  legend.textContent = compare
    ? "Bloco mais votado"
    : isUrna
      ? "Nº de urna líder por local · " + office.selectedOptions[0].text
      : (mode === "heat"
          ? "Concentração de "
          : mode === "points"
            ? "Por local · "
            : "Por bairro · ") + unit();
  if (isUrna) {
    scale.replaceChildren();
    let shownSum = 0;
    const stops = [];
    for (const item of urnaState.legend) {
      const span = document.createElement("span");
      span.style.setProperty("--dot", item.col);
      span.title = item.name;
      const shortName = item.name.split(" (")[0].split(" – ")[0];
      span.textContent = item.num + " · " + shortName + " (" + item.cnt + ")";
      scale.append(span);
      const p0 = urnaState.total ? (100 * shownSum) / urnaState.total : 0;
      shownSum += item.cnt;
      const p1 = urnaState.total ? (100 * shownSum) / urnaState.total : 0;
      stops.push(`${item.col} ${p0.toFixed(1)}% ${p1.toFixed(1)}%`);
    }
    if (urnaState.total > shownSum) {
      const rest = urnaState.total - shownSum;
      const span = document.createElement("span");
      span.style.setProperty("--dot", urnaOtherColor);
      span.textContent = "Outros (" + rest + ")";
      scale.append(span);
      const p0 = (100 * shownSum) / urnaState.total;
      stops.push(`${urnaOtherColor} ${p0.toFixed(1)}% 100%`);
    }
    $("footer div").style.background = stops.length
      ? "linear-gradient(90deg," + stops.join(",") + ")"
      : "#64748b";
  } else {
    scale.innerHTML = compare
      ? "<span>Esquerda</span><span>Centro</span><span>Direita</span><span>Empate / sem votos</span>"
      : mode === "heat"
        ? "Menor<span>Maior</span>"
        : "0<span>" +
          fmt(
            Math.max(
              0,
              ...(mode === "points"
                ? mapRows.map((c) => c.value)
                : rank.map((a) => a[1])),
            ),
          ) +
          "</span>";
  }
  if (compare) {
    const neighborhoods = Object.groupBy(mapRows, (c) => c.b);
    const tally = [0, 0, 0, 0];
    for (const arr of Object.values(neighborhoods)) {
      const scores = ["left", "middle", "right"].map((k) => sum(arr, k));
      const top = Math.max(...scores);
      tally[
        scores.filter((v) => v === top).length > 1 ? 3 : scores.indexOf(top)
      ]++;
    }
    legend.textContent = focusedFilter()
      ? display(focusedFilter()) + " · " + winner(mapRows)
      : "Bairros por bloco mais votado";
    if (mode === "margin")
      legend.textContent = focusedFilter()
        ? display(focusedFilter()) + " · " + winner(mapRows)
        : "Vantagem sobre o 2º bloco";
    for (const [i, span] of [...scale.children].entries()) {
      if (!focusedFilter()) span.textContent += " " + tally[i];
      span.hidden = i === 3 && !tally[i];
    }
  }
  if (isBlocHeat()) legend.textContent = "Concentração de votos";
  if (!isUrna)
    $("footer div").style.background = compare
      ? "linear-gradient(90deg,#e22456 33%,#ffb020 33% 66%,#2461e7 66%)"
      : mode === "points"
        ? "linear-gradient(90deg,transparent,#ff622d)"
        : "linear-gradient(90deg," + heatColors().join(",") + ")";
  const max = Math.max(1, ...mapRows.map((c) => c.value));
  if (mode === "areas" || mode === "margin") {
    const features = data.territorios_bairros?.features || [];
    let count = 0;
    for (const f of features) {
      const name =
        f.properties.bairro_puro || f.properties.nome.replace(/^Bairro /, "");
      const arr = mapRows.filter((c) => c.b === name);
      if (!arr.length || !f.geometry) continue;
      count++;
      const v = sum(arr, "value");
      L.geoJSON(f, {
        style: {
          color: "#fff",
          weight: 1,
          opacity: 0.6,
          fillColor: !v
            ? "#777"
            : compare
              ? mode === "margin"
                ? shade(arr)
                : blocColor(arr)
              : colors[Math.round((5 * v) / Math.max(1, rank[0][1]))],
          fillOpacity: mode === "margin" ? 0.88 : compare ? 0.73 : 0.64,
        },
      })
        .on("click", (ev) => inspectArea(name, ev))
        .addTo(group);
    }
    if (count < new Set(mapRows.map((c) => c.b)).size)
      warn("Há bairros sem polígonos. Consulte a camada Locais.");
  } else {
    for (const f of boundaryFeatures()) {
      const name =
        f.properties.bairro_puro || f.properties.nome.replace(/^Bairro /, "");
      L.geoJSON(f, { style: { stroke: false, fill: true, fillOpacity: 0 } })
        .on("click", (ev) => inspectArea(name, ev))
        .addTo(group);
    }
    for (const c of mapRows.filter(valid)) {
      if (isBlocHeat() && !c[heatSide]) continue;
      const dot = mode === "points";
      const uInfo = isUrna ? urnaState.byLoc.get(c) : null;
      if (isUrna && !uInfo) continue;
      L.circleMarker(pos(c), {
        radius: isUrna
          ? 6
          : dot
            ? 3 + 14 * Math.sqrt(c.value / max)
            : focusedFilter()
              ? 5
              : 8,
        color: "#fff",
        weight: isUrna ? 1.4 : 1,
        opacity: isUrna || dot ? 0.88 : focusedFilter() ? 1 : 0,
        fillColor: isUrna ? uInfo.color : dot ? "#ff622d" : "#14151c",
        fillOpacity: isUrna ? 0.92 : dot ? 0.62 : focusedFilter() ? 0.89 : 0,
      })
        .on("click", (ev) => {
          if (isUrna) {
            const popDiv = document.createElement("div");
            popDiv.className = "urna-pop";
            const head = document.createElement("strong");
            head.textContent = title(c.nm) + " · " + display(c.b);
            popDiv.append(head);
            for (const [idx, [num, nm, vts]] of uInfo.top3.entries()) {
              const line = document.createElement("div");
              const pct = uInfo.total
                ? ((100 * vts) / uInfo.total).toLocaleString("pt-BR", {
                    maximumFractionDigits: 1,
                  }) + "%"
                : "0%";
              line.textContent = `${idx + 1}º · Nº ${num} · ${nm} — ${fmt(vts)} (${pct})`;
              popDiv.append(line);
            }
            L.popup({ autoPan: false })
              .setLatLng(pos(c))
              .setContent(popDiv)
              .openOn(map);
            return;
          }
          const name = dot ? c.b : hitArea(ev, c.b);
          inspectArea(name);
          if (dot)
            L.popup({ autoPan: false })
              .setLatLng(pos(c))
              .setContent(popup(title(c.nm), [c]))
              .openOn(map);
        })
        .addTo(group);
    }
    if (isUrna) refreshLabels();
    if (!mapRows.some(valid)) warn("Sem coordenadas disponíveis.");
  }
  if (mode === "areas" && focusedFilter() && group.getLayers().length)
    map.fitBounds(group.getLayers()[0].getBounds(), padding());
  if (inspecting) {
    const features = boundaryFeatures().filter(
      (f) =>
        (f.properties.bairro_puro ||
          f.properties.nome.replace(/^Bairro /, "")) === district.value,
    );
    L.geoJSON(features, {
      interactive: false,
      style: {
        interactive: false,
        color: document.body.dataset.theme === "light" ? "#182333" : "#fff",
        weight: 2.6,
        fillOpacity: 0,
      },
    }).addTo(group);
  }
  if (isBlocHeat() && heatSide !== "value" && !sum(mapRows, heatSide))
    legend.textContent =
      sideNames[heatSide] + " sem votos registrados neste recorte.";
  else if (!sum(mapRows, "value"))
    warn(
      compare
        ? "Agrupe partidos em dois ou três blocos para comparar."
        : "Nenhum valor registrado nesta seleção.",
    );
}
function button(parent, label, fn, value) {
  let b = document.createElement("button");
  b.textContent = label;
  b.onclick = fn;
  if (value != null) {
    let s = document.createElement("strong");
    s.textContent = fmt(value);
    b.append(s);
  }
  parent.append(b);
  return b;
}
const standard = Object.freeze({
  PCB: "L",
  PCO: "L",
  PSOL: "L",
  PSTU: "L",
  REDE: "L",
  UP: "L",
  PCdoB: "L",
  PDT: "L",
  PSB: "L",
  PT: "L",
  PV: "L",
  MDB: "C",
  MOBILIZA: "C",
  PSD: "C",
  PSDB: "C",
  SOLIDARIEDADE: "C",
  CIDADANIA: "C",
  AGIR: "R",
  AVANTE: "R",
  DC: "R",
  PL: "R",
  PMB: "R",
  PODE: "R",
  PP: "R",
  PRTB: "R",
  REPUBLICANOS: "R",
  UNIÃO: "R",
  NOVO: "R",
  PRD: "R",
  MISSÃO: "R",
  DEMOCRATA: "R",
});
let byLocal = new Map(),
  key = "compare",
  assign = { ...standard, ...JSON.parse(localStorage.groupsCE || "{}") },
  options = [];
defaults.onclick = () => {
  for (const s of parties.querySelectorAll("select"))
    s.value = standard[s.dataset.party];
};
const partyOf = (r) =>
  r[1]
    .split(" – ")
    .pop()
    .replace(/^PC ?do ?B$/i, "PCdoB");
const records = (c) => c["v" + metric.value]?.[office.value] || [];
const display = (n) =>
  title(n)
    .replace(/\bSao\b/g, "São")
    .replace(/\bJoao\b/g, "João")
    .replace("Piraja", "Pirajá")
    .replace("Triangulo", "Triângulo")
    .replace("Romeirao", "Romeirão")
    .replace("Timbauba", "Timbaúba")
    .replace("Fátima", "Fátima")
    .replace("Fatima", "Fátima")
    .replace("Damiao", "Damião")
    .replace("Jose", "José")
    .replace("Antonio", "Antônio");
const filtered = (c) => !zone.value || String(c.z) === zone.value;
function fillAreas() {
  inspecting = false;
  district.replaceChildren(new Option("Todos os bairros", ""));
  for (let n of [
    ...new Set(data.colegios.filter(filtered).map((c) => c.b)),
  ].sort())
    district.add(new Option(display(n), n));
}
function hitArea(event, name) {
  if (!event?.latlng) return name;
  const p = map.latLngToContainerPoint(event.latlng);
  return (
    labelHits.find(
      (l) => Math.abs(l.x - p.x) < l.size - 5 && Math.abs(l.y - 9 - p.y) < 11,
    )?.name || name
  );
}
function inspectArea(name, event) {
  name = hitArea(event, name);
  if (![...district.options].some((o) => o.value === name)) return;
  if (document.body.classList.contains("full")) {
    document.body.classList.remove("full");
    expand.innerHTML = icon("maximize");
  }
  if (panel.inert) togglePanel.click();
  inspecting = !!name;
  district.value = name;
  filterTray.hidden = true;
  filterToggle.setAttribute("aria-expanded", "false");
  update();
  $(".scroll").scrollTop = 0;
  if (!reducedMotion.matches) {
    for (const el of panel.querySelectorAll(
      "#selection,.overview,#bloc,#stats,.neighborhoods",
    )) {
      el.getAnimations().forEach((a) => a.cancel());
      el.animate(
        [
          { opacity: 0.25, transform: "translateY(7px)" },
          { opacity: 1, transform: "translateY(0)" },
        ],
        { duration: 310, easing: "cubic-bezier(.2,.75,.3,1)" },
      );
    }
  }
  if (innerWidth < 900)
    scrollTo({
      top: name ? Math.max(0, panel.offsetTop - 145) : 0,
      behavior: reducedMotion.matches ? "instant" : "smooth",
    });
}
$("#backToCity").onclick = () => {
  const fit = !inspecting;
  inspectArea("");
  if (fit) resetView();
};
function selectArea(n) {
  inspecting = false;
  district.value = n;
  update(true);
  if (innerWidth < 850) scrollTo(0, 0);
}
function balance(arr) {
  const total = sum(arr, "value");
  return ["left", "middle", "right"]
    .map((k, i) => {
      const n = sum(arr, k);
      return (
        ["Esquerda", "Centro", "Direita"][i] +
        " " +
        fmt(n) +
        (total
          ? " (" +
            ((n / total) * 100).toLocaleString("pt-BR", {
              maximumFractionDigits: 1,
            }) +
            "%)"
          : "")
      );
    })
    .join(" · ");
}
// Cache projected paths per city; only the highlighted district changes.
let locatorCity,
  locatorPaths = [];
function drawLocator() {
  const ctx = locator.getContext("2d");
  ctx.clearRect(0, 0, locator.width, locator.height);
  if (locatorCity !== data) {
    locatorCity = data;
    locatorPaths = [];
    const features = data.territorios_bairros.features.filter(
      (f) => f.geometry,
    );
    const bounds = L.geoJSON(features).getBounds();
    if (bounds.isValid()) {
      const ul = L.CRS.EPSG3857.project(bounds.getNorthWest()),
        br = L.CRS.EPSG3857.project(bounds.getSouthEast());
      const scale = Math.min(222 / (br.x - ul.x), 160 / (ul.y - br.y));
      for (const f of features) {
        const path = new Path2D(),
          g = f.geometry;
        for (const polygon of g.type === "Polygon"
          ? [g.coordinates]
          : g.coordinates) {
          for (const ring of polygon) {
            ring.forEach(([lon, lat], i) => {
              const p = L.CRS.EPSG3857.project(L.latLng(lat, lon));
              const x = 120 + (p.x - (br.x + ul.x) / 2) * scale,
                y = 88 - (p.y - (br.y + ul.y) / 2) * scale;
              if (!i) path.moveTo(x, y);
              else path.lineTo(x, y);
            });
            path.closePath();
          }
        }
        locatorPaths.push([
          f.properties.bairro_puro || f.properties.nome.replace(/^Bairro /, ""),
          path,
        ]);
      }
    }
  }
  locator.hidden = !locatorPaths.length;
  const light = document.body.dataset.theme === "light";
  const visible = new Set(rows.map((c) => c.b));
  ctx.lineJoin = "round";
  ctx.lineWidth = 1.45;
  for (const [name, path] of locatorPaths) {
    ctx.strokeStyle = light ? "#977449" : "#dec18e";
    ctx.fillStyle = light ? "#99723524" : "#e5ca941c";
    if (zone.value && visible.has(name))
      ctx.fillStyle = light ? "#99723566" : "#e5ca9466";
    ctx.fill(path, "evenodd");
    ctx.stroke(path);
  }
  for (const [name, path] of locatorPaths)
    if (name === district.value) {
      ctx.fillStyle = light ? "#8c531f" : "#ffdd9f";
      ctx.fill(path, "evenodd");
    }
}
function update(fit = false) {
  if (!data) return;
  const all = data.colegios.filter(filtered).map((c) => {
    let value = c[key] ?? 0,
      left = 0,
      middle = 0,
      right = 0,
      total = 0;
    if (!voting.hidden)
      for (const r of records(c)) {
        const p = partyOf(r);
        total += r[2];
        if (assign[p] === "L") left += r[2];
        if (assign[p] === "C") middle += r[2];
        if (assign[p] === "R") right += r[2];
        if (
          (!party.value || p === party.value) &&
          (!candidate.value || String(r[0]) === candidate.value)
        )
          value += r[2];
      }
    return {
      ...c,
      value: key === "compare" ? left + middle + right : value,
      left,
      middle,
      right,
      total,
    };
  });
  byLocal = new Map(data.colegios.filter(filtered).map((c, i) => [c, all[i]]));
  rows = all.filter((c) => !district.value || district.value === c.b);
  mapRows = inspecting ? all : rows;
  selection.hidden = !district.value;
  selectionName.textContent = district.value ? display(district.value) : "";
  $("#filtersPanel").classList.toggle("drilled", !!district.value);
  chooseArea.textContent = district.selectedOptions[0].text;
  resetArea.hidden = inspecting || (!district.value && !zone.value);
  resetArea.textContent =
    (district.value ? display(district.value) : "Zona " + zone.value) + "　×";
  resetArea.onclick = () => {
    zone.value = "";
    fillAreas();
    update(true);
  };
  choose.textContent = candidate.selectedOptions[0]?.text || "Todos";
  summary.replaceChildren();
  splitBar.replaceChildren();
  scope.textContent = [
    voting.hidden
      ? unit().replace(/^./, (x) => x.toUpperCase())
      : office.selectedOptions[0].text + " · 20" + metric.value,
    zone.value ? "Zona " + zone.value : "",
    district.value ? display(district.value) : "",
    key === "24" ? (candidate.value ? candidate.value : party.value) : "",
  ]
    .filter(Boolean)
    .join(" · ");
  sourceNote.textContent = voting.hidden ? "" : notice.textContent;
  sourceNote.hidden = voting.hidden;
  headline.replaceChildren();
  drawLocator();
  if (key === "compare") {
    const result = lead(rows);
    const label = document.createElement("strong");
    label.textContent = result.name;
    const amount = document.createElement("span");
    amount.textContent = result.diff
      ? result.share.toLocaleString("pt-BR", { maximumFractionDigits: 1 }) + "%"
      : "";
    headline.append(label, amount);
    if (result.diff) {
      const note = document.createElement("p");
      note.textContent = "Vantagem de " + result.pp + " p.p. sobre o 2º bloco";
      headline.append(note);
    }
  }

  if (key === "compare") {
    configure.firstChild.textContent = Object.keys(standard).some(
      (p) => assign[p] !== standard[p],
    )
      ? "Personalizado "
      : "Ver partidos ";
    const count = sum(rows, "value");
    for (const [i, field] of ["left", "middle", "right"].entries()) {
      const n = sum(rows, field),
        line = document.createElement("button"),
        marker = document.createElement("u");
      line.dataset.field = field;
      line.classList.toggle("picked", isBlocHeat() && heatSide === field);
      line.title = "Ver concentração de votos no mapa";
      line.onclick = () => {
        const target = isBlocHeat() && heatSide === field ? "value" : field;
        if (!isBlocHeat()) {
          setMode("urna");
          heatSide = target;
          update();
        } else heatChoice.querySelector('[data-side="' + target + '"]').click();
        if (innerWidth < 900) scrollTo(0, 0);
      };
      line.textContent = ["Esquerda", "Centro", "Direita"][i];
      line.style.setProperty(
        "--dot",
        ["var(--red)", "var(--gold)", "var(--blue)"][i],
      );
      const v = document.createElement("strong");
      v.textContent = count
        ? ((100 * n) / count).toLocaleString("pt-BR", {
            minimumFractionDigits: 1,
            maximumFractionDigits: 1,
          }) + "%"
        : "—";
      const number = document.createElement("span");
      number.textContent = fmt(n);
      line.append(number);
      marker.style.setProperty("--pct", (100 * n) / (count || 1) + "%");
      marker.style.color = ["var(--red)", "var(--gold)", "var(--blue)"][i];
      line.append(v);
      if (n) {
        marker.style.background = "currentColor";
        marker.style.flex = String(n);
        splitBar.append(marker);
      }
      summary.append(line);
    }
    summary.append(
      count === sum(rows, "total")
        ? ""
        : fmt(count) + " de " + fmt(sum(rows, "total")) + " votos disponíveis",
    );
  }
  if (isBlocHeat()) {
    headline.replaceChildren();
    const value = document.createElement("strong"),
      note = document.createElement("p");
    value.textContent = fmt(sum(rows, heatSide));
    note.textContent =
      heatSide === "value"
        ? "Votos contabilizados"
        : "Votos · " + sideNames[heatSide];
    headline.append(value, note);
  }
  if (key !== "compare") {
    const label = document.createElement("strong"),
      detail = document.createElement("p");
    label.textContent = fmt(sum(rows, "value"));
    detail.textContent =
      key === "24" ? candidate.selectedOptions[0].text : unit();
    headline.append(label, detail);
  }
  const metrics = [
    [sum(rows, "el"), "Eleitores"],
    [rows.length, "Locais"],
    [sum(rows, "sec"), "Seções"],
  ];
  if (key === "el") metrics.shift();
  else if (key === "sec") metrics.pop();
  stats.innerHTML = metrics
    .map(([n, s]) => "<div><strong>" + fmt(n) + "</strong>" + s + "</div>")
    .join("");
  const sums = new Map();
  for (const c of all) sums.set(c.b, (sums.get(c.b) || 0) + c[amountKey()]);
  rank = [...sums].sort((a, b) => b[1] - a[1]);
  rankTitle.textContent =
    key === "compare" && !isBlocHeat()
      ? "Resultado por bairro"
      : "Bairros por " + unit();
  ranking.replaceChildren();
  rank.slice(0, 6).forEach(([n, v], i) => {
    let b = button(ranking, display(n), () => selectArea(n), v);
    b.classList.toggle("chosen", district.value === n);
    if (key === "compare" && !isBlocHeat()) {
      const arr = all.filter((c) => c.b === n);
      b.querySelector("strong").textContent = winner(arr);
      b.style.setProperty("--dot", blocColor(arr));
      return;
    }
    let e = document.createElement("em");
    e.textContent = "0" + (i + 1);
    b.prepend(e);
    b.classList.toggle("chosen", district.value === n);
    b.insertBefore(document.createElement("u"), b.querySelector("strong"));
    b.style.setProperty("--w", (100 * v) / (rank[0][1] || 1) + "%");
  });
  if (district.value) {
    rankTitle.textContent = "Locais de votação";
    more.textContent = "Ver todos";
    more.onclick = () => $("#search").click();
    ranking.replaceChildren();
    for (const c of [...rows]
      .sort((a, b) => b[amountKey()] - a[amountKey()])
      .slice(0, 6)) {
      const row = button(
        ranking,
        display(c.nm),
        () => {
          if (!valid(c)) return;
          map.setView(pos(c), 16);
          L.popup()
            .setLatLng(pos(c))
            .setContent(popup(title(c.nm), [c]))
            .openOn(map);
        },
        c[amountKey()],
      );
      row.title = c.nm;
      row.disabled = !valid(c);
    }
  } else {
    more.onclick = listAreas;
  }
  more.setAttribute(
    "aria-label",
    district.value ? "Ver todos os locais" : "Ver todos os bairros",
  );
  if (fit) resetView();
  draw();
}
function candidates() {
  candidate.replaceChildren(new Option("Todos os candidatos", ""));
  for (const [id, n] of options)
    if (!party.value || partyOf([id, n]) === party.value)
      candidate.add(new Option(id + " · " + n, id));
  update();
}
function partiesForOffice() {
  const list = data.colegios.flatMap(records);
  options = [...new Map(list.map((r) => [r[0], r])).values()].sort((a, b) =>
    a[1].localeCompare(b[1]),
  );
  party.replaceChildren(new Option("Todos os partidos", ""));
  for (const p of [...new Set(list.map(partyOf))].sort())
    party.add(new Option(p, p));
  notice.textContent =
    (metric.value === "26" ? "2026 · Dados não verificados. " : "") +
    "Votos disponíveis por local, sujeitos a lacunas.";
  candidates();
}
function setOffice() {
  office.replaceChildren();
  for (const [k, n] of Object.entries(
    metric.value === "24"
      ? { pref: "Prefeito", ver: "Vereador" }
      : {
          p1: "Presidente · 1º turno",
          p2: "Presidente · 2º turno",
          gov: "Governador",
          sen: "Senador",
          df: "Deputado federal",
          de: "Deputado estadual",
        },
  ))
    office.add(new Option(n, k));
  partiesForOffice();
}
function setKey(k) {
  const previous = key;
  key = k;
  for (let b of document.querySelectorAll("#tabs button"))
    b.classList.toggle("selected", b.dataset.key === k);
  voting.hidden = k === "el" || k === "sec";
  single.hidden = k === "compare";
  bloc.hidden = !single.hidden;
  setMode(
    voting.hidden && mode === "urna"
      ? "points"
      : k !== "compare" && mode === "margin"
        ? "urna"
        : mode,
  );
  if (k === "24" && previous !== k) {
    filterTray.hidden = false;
    filterToggle.setAttribute("aria-expanded", "true");
  } else if (k !== previous) {
    filterTray.hidden = true;
    filterToggle.setAttribute("aria-expanded", "false");
  }
  if (!voting.hidden && !office.length) setOffice();
  else update();
}
function init() {
  zone.replaceChildren(new Option("Todas", ""));
  for (const z of [...new Set(data.colegios.map((c) => c.z))].sort(
    (a, b) => a - b,
  ))
    zone.add(new Option(z + "ª", z));
  fillAreas();
  const has24 = data.colegios.some((c) => c.v24?.pref?.length || c.v24?.ver?.length);
  metric.value = has24 ? "24" : "26";
  office.replaceChildren();
  candidate.replaceChildren();
  party.replaceChildren();
  setKey(key);
  resetView();
}
clearAll.onclick = () => {
  filterTray.hidden = true;
  filterToggle.setAttribute("aria-expanded", "false");
  heatSide = "value";
  softness.value = 55;
  radius.value = 650;
  setMode("urna");
  init();
  draw();
};
for (const b of document.querySelectorAll("#tabs button"))
  b.onclick = () => {
    setKey(b.dataset.key);
  };
zone.onchange = () => {
  fillAreas();
  update(true);
};
metric.onchange = setOffice;
office.onchange = partiesForOffice;
party.onchange = candidates;
chooseArea.onclick = () =>
  pick(
    "Bairro",
    [...district.options].map((o) => [o.text, () => selectArea(o.value)]),
  );
choose.onclick = () =>
  pick(
    "Nome ou número",
    [...candidate.options].map((o) => [
      o.text,
      () => {
        candidate.value = o.value;
        update();
      },
    ]),
  );
configure.onclick = () => {
  parties.replaceChildren();
  for (const o of Object.keys(standard)
    .sort()
    .map((value) => ({ value }))) {
    const label = document.createElement("label");
    label.textContent =
      o.value +
      " · " +
      fmt(
        rows
          .flatMap(records)
          .filter((r) => partyOf(r) === o.value)
          .reduce((a, r) => a + r[2], 0),
      );
    const s = document.createElement("select");
    s.dataset.party = o.value;
    s.add(new Option("Fora da comparação", ""));
    s.add(new Option("Esquerda", "L"));
    s.add(new Option("Centro", "C"));
    s.add(new Option("Direita", "R"));
    s.value = assign[o.value] || "";
    label.append(s);
    parties.append(label);
  }
  groups.showModal();
};
apply.onclick = () => {
  const selects = [...parties.querySelectorAll("select")];
  if (new Set(selects.map((s) => s.value).filter(Boolean)).size < 2)
    return alert("Selecione pelo menos dois blocos.");
  for (const s of selects) assign[s.dataset.party] = s.value;
  localStorage.groupsCE = JSON.stringify(assign);
  groups.close();
  update();
};
function setMode(m) {
  mode = m;
  for (const b of document.querySelectorAll("nav button")) {
    b.classList.toggle("active", b.dataset.mode === m);
    b.hidden =
      (key !== "compare" && b.dataset.mode === "margin") ||
      (voting.hidden && b.dataset.mode === "urna");
    areaName.textContent = key === "compare" ? "Vencedor" : "Bairros";
  }
}

async function loadCity(id) {
  const ticket = ++request;
  try {
    await citiesReady;
    const info = cities?.find((c) => String(c.cd) === String(id));
    const uf = (info?.uf || "CE").toLowerCase();
    const d = await (await fetch(uf + "/data/" + id + "_rich.json")).json();
    if (ticket !== request) return;
    data = d;
    const ufTag = d.sg_uf || info?.uf;
    town.textContent = d.nm_municipio + (ufTag ? " · " + ufTag : "");
    init();
  } catch (e) {
    console.error(e);
    alert("Erro ao abrir os dados municipais.");
  }
}
function pick(h, list) {
  heading.textContent = h;
  const input = $("#picker input");
  input.value = "";
  input.oninput = () => {
    results.replaceChildren();
    let shown = 0;
    for (let [s, fn, v] of list)
      if (fold(s).includes(fold(input.value))) {
        button(
          results,
          s,
          () => {
            picker.close();
            fn();
          },
          v,
        );
        if (++shown >= 150) break;
      }
    if (!results.children.length) results.textContent = "Nenhum resultado.";
  };
  input.oninput();
  picker.showModal();
  input.focus();
}
city.onclick = () => {
  const ufs = [...new Set((cities || []).map((c) => c.uf).filter(Boolean))];
  pick(
    ufs.length > 2
      ? `Municípios · ${ufs.length} UFs (${fmt(cities.length)})`
      : ufs.length > 1
        ? "Municípios · " + ufs.join(" · ")
        : "Municípios do Ceará",
    (cities || []).map((c) => [
      c.nome + (c.uf ? " · " + c.uf : ""),
      () => loadCity(c.cd),
      c.eleitores,
    ]),
  );
};
const listAreas = () =>
  pick(
    "Bairros · " + unit() + (isBlocHeat() ? " · " + sideNames[heatSide] : ""),
    rank.map(([n, v]) => [
      display(n) +
        (key === "compare" && !isBlocHeat()
          ? " · " +
            winner(
              data.colegios
                .filter(filtered)
                .filter((c) => c.b === n)
                .map((c) => byLocal.get(c)),
            )
          : ""),
      () => selectArea(n),
      v,
    ]),
  );
$("#search").onclick = () =>
  pick(
    "Locais · " + unit(),
    rows.filter(valid).map((c) => [
      title(c.nm + " · " + c.b),
      () => {
        map.setView(pos(c), 16, { animate: false });
        map.panBy([-inset() / 2, 0], { animate: false });
        L.popup()
          .setLatLng(pos(c))
          .setContent(popup(title(c.nm + " · " + c.end), [c]))
          .openOn(map);
      },
      c[amountKey()],
    ]),
  );
document.querySelectorAll("nav button").forEach(
  (b) =>
    (b.onclick = () => {
      setMode(b.dataset.mode);
      update();
    }),
);
const panel = $("#filtersPanel"),
  togglePanel = $("#panelToggle");
togglePanel.onclick = () => {
  const closed = document.body.classList.toggle("panelClosed");
  panel.inert = closed;
  togglePanel.setAttribute("aria-expanded", String(!closed));
  togglePanel.title = closed ? "Mostrar painel" : "Recolher painel";
  togglePanel.setAttribute("aria-label", togglePanel.title);
  refreshLabels();
};
panel.addEventListener("transitionend", (event) => {
  if (event.target === panel) refreshLabels();
});
expand.onclick = () => {
  expand.innerHTML = icon(
    document.body.classList.toggle("full") ? "minimize" : "maximize",
  );
  map.invalidateSize();
  resetView();
};
exportBtn.onclick = () => {
  let csv = [
    [
      "Município",
      "Bairro",
      "Local",
      "Eleitores",
      "Seções",
      key === "compare"
        ? "Votos agrupados"
        : voting.hidden
          ? "Valor em " + unit()
          : metric.selectedOptions[0].text +
            " " +
            office.selectedOptions[0].text +
            " " +
            party.selectedOptions[0].text +
            " " +
            candidate.selectedOptions[0].text,
      "Esquerda",
      "Centro",
      "Direita",
    ],
    ...rows.map((c) => [
      town.textContent,
      c.b,
      c.nm,
      c.el,
      c.sec,
      c.value,
      c.left,
      c.middle,
      c.right,
    ]),
  ]
    .map((r) =>
      r.map((v) => '"' + String(v).replaceAll('"', '""') + '"').join(";"),
    )
    .join("\r\n");
  let a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob(["\ufeff", csv], { type: "text/csv" }));
  a.download = town.textContent + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
const citiesReady = fetch("cities_index.json")
  .then((r) => r.json())
  .then((d) => (cities = d));
loadCity(new URLSearchParams(location.search).get("city") || 14478);
new ResizeObserver(() =>
  map.invalidateSize({ animate: false, pan: true, debounceMoveend: true }),
).observe($("article"));

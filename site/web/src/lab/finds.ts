// LAB ONLY (Job 1): "Past finds". Every fungus record the lab holds: its own iNaturalist/GBIF download plus the
// "Cyprus Mushroom Finds" project's main table (museum specimens, DNA records, research papers...), merged by
// experiments/01-past-finds/merge_finds_project.py. A button on the map turns the layer on; a panel filters by years,
// months, group, source and how exact the place is, and can play through the years. A summary box says what is
// being collected; finds with no usable place are listed apart (never placed on the map).
// Location groups ("lq"): solid dot = exact spot (within 500 m); paler dot = likely exact (no accuracy value, not
// proven); rings = within 1 km / near a named village / rough area; white dot with a ring = blurred on purpose
// (by the source, or moved up to 1 km in the public copy). Finds at the same point are stacked into one mark with a
// count. Tapping a mark lists its records; for rings it also shades the area the find could be in.
// Photos: linked from the original address (never copied), only when the licence allows reuse.
import * as maplibregl from "maplibre-gl";
import "../styles/finds.css";

type Group = "mushroom" | "lichen" | "other" | "unknown";
type Loc = "exact" | "likely" | "km1" | "village" | "area" | "blurred";
type Src = "inat" | "gbif" | "genbank" | "paper" | "other";
type Grow = "tree" | "sapro" | "unsorted";
interface Rec {
  id: string; name: string | null; common: string | null; date: string | null; year: number | null; month: number | null;
  lat: number; lon: number; acc_m: number | null; group: Group; kind: string;
  source: string; link: string | null; observer: string | null; licence: string;
  photo: { url: string; licence: string; credit: string | null } | null; has_photo: boolean; district: string | null;
  lq: Loc | "none"; sg: Src; grow: Grow; new?: boolean; note?: string; place?: string; idc?: string; pchk?: boolean;
  hosts?: string; alt?: number; pg?: string; hab?: string; season?: string;
  moved?: boolean;   // public copy only: a spot that could be exact, moved up to 1 km (make_public_finds.py)
}

const COLOURS: Record<Group, string> = { mushroom: "#d6336c", lichen: "#1c7ed6", other: "#6741d9", unknown: "#868e96" };
const GROUPS: [Group, string][] = [["mushroom", "Mushrooms"], ["lichen", "Lichens"], ["other", "Other fungi"], ["unknown", "Not named"]];
const LOCS: [Loc, string][] = [["exact", "Exact spot"], ["likely", "Likely exact"], ["km1", "Within 1 km"],
  ["village", "Near a village"], ["area", "Rough area"], ["blurred", "Blurred"]];
const LOC_RANK: Record<Loc, number> = { exact: 6, likely: 5, km1: 4, village: 3, blurred: 2, area: 1 };
const SOURCES: [Src, string][] = [["inat", "iNaturalist photos"], ["gbif", "Museums (GBIF)"], ["genbank", "DNA (GenBank)"],
  ["paper", "Research papers"], ["other", "Other"]];
const GROWS: [Grow, string][] = [["tree", "With trees"], ["sapro", "On wood or dead matter"], ["unsorted", "Not sorted"]];
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const FIRST_YEAR = 1980;                       // older records are kept in the "before" step of the slider
const LAYER = "finds-dot", COUNT = "finds-count", AREA = "finds-area";

/** A circle of `m` metres around a point, as a polygon (the area a rough find could be in). */
function circle(lon: number, lat: number, m: number): GeoJSON.Feature {
  const pts: [number, number][] = [];
  for (let k = 0; k <= 64; k++) {
    const a = (k / 64) * 2 * Math.PI;
    pts.push([lon + (m * Math.cos(a)) / (111320 * Math.cos((lat * Math.PI) / 180)), lat + (m * Math.sin(a)) / 110540]);
  }
  return { type: "Feature", properties: {}, geometry: { type: "Polygon", coordinates: [pts] } };
}
const km = (m: number) => (m >= 1000 ? `${Math.round(m / 100) / 10} km`.replace(".0 km", " km") : `${Math.round(m)} m`);
const esc = (s: unknown) => String(s ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const fmtDate = (d: string | null) => d ? new Date(d + (d.length === 7 ? "-01" : "")).toLocaleDateString("en-GB",
  d.length === 7 ? { month: "long", year: "numeric" } : { day: "numeric", month: "short", year: "numeric" }) : "Date not given";

export class PastFinds {
  private recs: Rec[] = [];
  private unplaced: Rec[] = [];                // finds with no usable place: listed, never put on the map
  private stacks = new Map<string, number[]>(); // point -> indices of the records shown there
  private on = false;
  private from = FIRST_YEAR - 1;               // FIRST_YEAR - 1 means "all years before FIRST_YEAR too"
  private to = new Date().getFullYear();
  private months = new Set<number>();          // empty = all months
  private groups = new Set<Group>(GROUPS.map(([g]) => g));
  private locs = new Set<Loc>(LOCS.map(([l]) => l));
  private srcs = new Set<Src>(SOURCES.map(([s]) => s));
  private grows = new Set<Grow>(GROWS.map(([g]) => g));
  private onlyNew = false;
  private full = false;                        // true = the full file with exact spots (local lab only)
  private timer = 0;
  private panel: HTMLElement;
  private btn!: HTMLButtonElement;
  private card: HTMLElement;                   // the tapped record (docked card, not a map popup: it fits phones)
  private ring: maplibregl.Marker;

  constructor(private map: maplibregl.Map, private dataUrl: string, stage: HTMLElement) {
    this.panel = document.createElement("section");
    this.panel.className = "finds-panel";
    this.panel.hidden = true;
    this.panel.setAttribute("aria-label", "Past finds filters");
    this.card = document.createElement("section");
    this.card.className = "find-card";
    this.card.hidden = true;
    this.card.setAttribute("aria-label", "Past find record");
    stage.append(this.panel, this.card);
    const ringEl = document.createElement("div");
    ringEl.className = "find-ring";
    ringEl.setAttribute("aria-hidden", "true");
    this.ring = new maplibregl.Marker({ element: ringEl });
  }

  private closeCard() { this.card.hidden = true; this.ring.remove(); this.setArea(null); }

  private setArea(r: Rec | null) {
    const src = this.map.getSource("finds-area") as maplibregl.GeoJSONSource | undefined;
    const show = r && r.acc_m && r.lq !== "exact" && r.lq !== "likely" && r.lq !== "none";
    src?.setData({ type: "FeatureCollection", features: show ? [circle(r.lon, r.lat, r.acc_m!)] : [] });
  }

  /** The map button (a MapLibre control). */
  control(): maplibregl.IControl {
    return {
      onAdd: () => {
        const div = document.createElement("div");
        div.className = "maplibregl-ctrl maplibregl-ctrl-group";
        this.btn = document.createElement("button");
        this.btn.type = "button";
        this.btn.className = "ctrl-finds";
        this.btn.innerHTML = `<span class="finds-dot-icon" aria-hidden="true"></span><span>Past finds</span>`;
        this.btn.setAttribute("aria-pressed", "false");
        this.btn.dataset.tip = "Lab: every fungus record we hold (photos, museums, DNA, research papers).";
        this.btn.addEventListener("click", () => this.toggle());
        div.append(this.btn);
        return div;
      },
      onRemove: () => this.btn.parentElement?.remove(),
    };
  }

  private async toggle() {
    this.on = !this.on;
    this.btn.setAttribute("aria-pressed", String(this.on));
    this.btn.classList.toggle("on", this.on);
    if (this.on && !this.recs.length) {
      this.btn.classList.add("busy");
      try {
        const d = await fetch(this.dataUrl, { cache: "no-cache" }).then((r) => r.json());
        this.recs = d.records as Rec[];
        this.unplaced = (d.unplaced ?? []) as Rec[];
        this.full = String(d.privacy ?? "").startsWith("FULL");
      } catch {
        this.panel.hidden = false;
        this.panel.innerHTML = `<p class="fp-note">Could not load the finds file.</p>`;
        return;
      } finally { this.btn.classList.remove("busy"); }
      // Tapped before the map finished loading: wait for it, or adding the layer fails.
      if (!this.map.isStyleLoaded()) await new Promise((ok) => this.map.once("idle", ok));
      this.addLayer();
      this.renderPanel();
    }
    this.panel.hidden = !this.on;
    if (this.on) this.placePanel();
    for (const id of [LAYER, COUNT, AREA, AREA + "-line"])
      if (this.map.getLayer(id)) this.map.setLayoutProperty(id, "visibility", this.on ? "visible" : "none");
    if (!this.on) { this.stop(); this.closeCard(); }
    document.documentElement.classList.toggle("finds-on", this.on);
  }

  private addLayer() {
    this.map.addSource("finds", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    const colour: maplibregl.ExpressionSpecification = ["match", ["get", "g"],
      "mushroom", COLOURS.mushroom, "lichen", COLOURS.lichen, "other", COLOURS.other, COLOURS.unknown];
    // The tapped find's possible area (only for rings): shaded circle with a dashed edge, under the dots.
    this.map.addSource("finds-area", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    this.map.addLayer({ id: AREA, type: "fill", source: "finds-area", paint: { "fill-color": "#d6336c", "fill-opacity": 0.12 } });
    this.map.addLayer({ id: AREA + "-line", type: "line", source: "finds-area",
      paint: { "line-color": "#d6336c", "line-width": 2, "line-dasharray": [2, 2], "line-opacity": 0.8 } });
    const lq = (v: Record<Loc, number>) => ["match", ["get", "lq"], "exact", v.exact, "likely", v.likely, "km1", v.km1,
      "village", v.village, "area", v.area, v.blurred] as unknown as maplibregl.ExpressionSpecification;
    // Size grows with the number of finds stacked at the point (square root, capped).
    const size = (base: number) => ["+", base, ["min", 14, ["*", 1.3, ["sqrt", ["-", ["get", "n"], 1]]]]];
    this.map.addLayer({
      id: LAYER, type: "circle", source: "finds",
      layout: { "circle-sort-key": ["get", "rank"] },
      paint: {
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, size(4), 12, size(6), 15, size(8)] as unknown as maplibregl.ExpressionSpecification,
        "circle-color": ["case", ["==", ["get", "lq"], "blurred"], "#ffffff", colour],
        "circle-opacity": lq({ exact: 0.95, likely: 0.6, km1: 0.25, village: 0.15, area: 0.06, blurred: 0.85 }),
        "circle-stroke-color": ["match", ["get", "lq"], ["exact", "likely"], "#ffffff", colour],
        "circle-stroke-width": lq({ exact: 1.5, likely: 1, km1: 2.5, village: 2, area: 1.2, blurred: 2 }),
        "circle-stroke-opacity": lq({ exact: 1, likely: 1, km1: 1, village: 1, area: 0.6, blurred: 1 }),
      },
    });
    this.map.addLayer({
      id: COUNT, type: "symbol", source: "finds", filter: [">", ["get", "n"], 1],
      layout: { "text-field": ["to-string", ["get", "n"]], "text-font": ["Noto Sans Medium"], "text-size": 11,
        "text-allow-overlap": true, "text-ignore-placement": true, "symbol-sort-key": ["get", "rank"] },
      paint: { "text-color": "#2b2b2b", "text-halo-color": "#ffffff", "text-halo-width": 1.5 },
    });
    this.applyFilter();
  }

  /** Every filter except the years (the Play button steps through the years itself). */
  private kept(r: Rec) {
    return this.groups.has(r.group) && this.srcs.has(r.sg) && this.grows.has(r.grow)
      && (r.lq === "none" || this.locs.has(r.lq)) && (!this.onlyNew || !!r.new) && (!this.months.size || this.months.has(r.month ?? 0));
  }

  private shown(r: Rec) {
    if (!this.kept(r)) return false;
    if (this.from >= FIRST_YEAR && (r.year ?? 0) < this.from) return false;
    if (this.to < new Date().getFullYear() && (!r.year || r.year > this.to)) return false;
    return true;
  }

  /** Rebuild the marks from the records that pass the filters: one mark per point, with how many finds are there. */
  private applyFilter() {
    this.stacks.clear();
    const shown: number[] = [];
    this.recs.forEach((r, i) => {
      if (!this.shown(r)) return;
      shown.push(i);
      const k = `${r.lon.toFixed(5)},${r.lat.toFixed(5)}`;
      const s = this.stacks.get(k); if (s) s.push(i); else this.stacks.set(k, [i]);
    });
    const features: GeoJSON.Feature[] = [];
    for (const [k, idx] of this.stacks) {
      const rs = idx.map((i) => this.recs[i]);
      const best = rs.reduce((a, b) => (LOC_RANK[b.lq as Loc] > LOC_RANK[a.lq as Loc] ? b : a));
      const g = rs.some((r) => r.group === "mushroom") ? "mushroom" : best.group;
      features.push({ type: "Feature", geometry: { type: "Point", coordinates: [best.lon, best.lat] },
        properties: { k, n: rs.length, lq: best.lq, g, rank: LOC_RANK[best.lq as Loc] * 10000 + Math.min(rs.length, 9999) } });
    }
    (this.map.getSource("finds") as maplibregl.GeoJSONSource | undefined)?.setData({ type: "FeatureCollection", features });
    const c = this.panel.querySelector(".fp-count");
    if (c) c.textContent = `${shown.length.toLocaleString("en")} of ${this.recs.length.toLocaleString("en")} on the map`;
    const yl = this.panel.querySelector(".fp-years");
    if (yl) yl.textContent = this.from === this.to ? String(this.from)
      : `${this.from < FIRST_YEAR ? `before ${FIRST_YEAR}` : this.from} – ${this.to}`;
    this.renderSummary(shown.map((i) => this.recs[i]));
  }

  /** "What we're collecting": the shown finds by source, by how exact the place is, and by month; plus the unplaced. */
  private renderSummary(rs: Rec[]) {
    const box = this.panel.querySelector(".fp-sum-body");
    if (!box) return;
    const off = this.unplaced.filter((r) => this.shown(r));
    const bars = (rows: [string, number, string][]) => {
      const max = Math.max(1, ...rows.map(([, n]) => n));
      return rows.map(([label, n, cls]) => `<div class="fs-row"><span class="fs-l">${label}</span>
        <span class="fs-bar"><i class="${cls}" style="width:${Math.max(n ? 2 : 0, (n / max) * 100)}%"></i></span><span class="fs-n">${n.toLocaleString("en")}</span></div>`).join("");
    };
    const count = <T,>(f: (r: Rec) => T, v: T) => rs.filter((r) => f(r) === v).length;
    const months = MONTHS.map((m, i) => [m, rs.filter((r) => r.month === i + 1).length] as [string, number]);
    const mMax = Math.max(1, ...months.map(([, n]) => n));
    box.innerHTML = `
      <div class="fs-title">Where the records come from</div>
      ${bars(SOURCES.map(([s, label]) => [label, count((r) => r.sg, s), "src-" + s]))}
      <div class="fs-title">How exact the place is</div>
      ${bars(LOCS.filter(([l]) => this.recs.some((r) => r.lq === l)).map(([l, label]) =>
        [l === "blurred" && !this.full ? "Moved or blurred" : label, count((r) => r.lq, l), "lq-" + l]))}
      <div class="fs-title">Month of the find</div>
      <div class="fs-months">${months.map(([m, n]) => `<span title="${m}: ${n}"><i style="height:${(n / mMax) * 100}%"></i><b>${m[0]}</b></span>`).join("")}</div>
      <button type="button" class="fs-off">${off.length.toLocaleString("en")} more finds have no usable place: see the list ›</button>`;
    box.querySelector(".fs-off")!.addEventListener("click", () => this.showUnplaced(off));
  }

  /** The finds with no usable place, grouped by the place name the source wrote. */
  private showUnplaced(off: Rec[]) {
    // One group per place, whatever the spelling ("Mésa Potamós" = "Mesa Potamos"); "Cyprus" or "sine loc." = no place.
    const norm = (s: string) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
    const by = new Map<string, [string, Rec[]]>();
    for (const r of off) {
      const p = (r.place ?? "").replace(/^cyprus[:,]?\s*/i, "").trim();
      const none = !p || /^(sine loc|cyprus|no locality|unknown)\b/i.test(p);
      const label = none ? "No place given (only “Cyprus” or nothing)" : p;
      const k = none ? "~none" : norm(p);
      const g = by.get(k); if (g) g[1].push(r); else by.set(k, [label, [r]]);
    }
    const groups = [...by.values()].sort((a, b) => b[1].length - a[1].length);
    this.ring.remove(); this.setArea(null);
    this.card.innerHTML = `<button type="button" class="fc-close" aria-label="Close the list">×</button>
      <div class="fp-name">Not on the map: ${off.length.toLocaleString("en")} finds</div>
      <p class="fp-meta">The source gives no usable place: none at all, a name we could not find, or a name several villages share.
        Species and date still count for the season. Nothing is placed by guessing.</p>
      <div class="fu-list">${groups.map(([place, list]) => `<details><summary><b>${esc(place)}</b> · ${list.length}</summary><ul>
        ${list.sort((a, b) => (a.date ?? "").localeCompare(b.date ?? "")).map((r) => `<li><em>${esc(r.name ?? "Not named")}</em> · ${r.date || !r.season ? esc(fmtDate(r.date)) : esc(r.season)}
          · ${r.link ? `<a href="${esc(r.link)}" target="_blank" rel="noopener">${esc(r.source.split(" · ")[0])}</a>` : esc(r.source.split(" · ")[0])}${r.pg ? `, p. ${esc(r.pg)}` : ""}</li>`).join("")}
      </ul></details>`).join("")}</div>`;
    this.card.hidden = false;
    this.card.querySelector(".fc-close")!.addEventListener("click", () => this.closeCard());
  }

  /** Drag the panel by its top bar (mouse or finger). Where it was left is remembered on this device. */
  private dragSetup() {
    const head = this.panel.querySelector<HTMLElement>(".fp-head")!;
    let dx = 0, dy = 0, id = -1;
    head.addEventListener("pointerdown", (e) => {
      if ((e.target as HTMLElement).closest("button")) return;
      const r = this.panel.getBoundingClientRect();
      dx = e.clientX - r.left; dy = e.clientY - r.top; id = e.pointerId;
      head.setPointerCapture(id); this.panel.classList.add("dragging"); e.preventDefault();
    });
    head.addEventListener("pointermove", (e) => {
      if (e.pointerId !== id) return;
      const box = this.panel.offsetParent!.getBoundingClientRect();
      this.movePanel(e.clientX - dx - box.left, e.clientY - dy - box.top);
    });
    const end = (e: PointerEvent) => {
      if (e.pointerId !== id) return;
      id = -1; this.panel.classList.remove("dragging");
      try { localStorage.setItem("lab-finds-panel", JSON.stringify([this.panel.offsetLeft, this.panel.offsetTop])); } catch { /* no storage */ }
    };
    head.addEventListener("pointerup", end);
    head.addEventListener("pointercancel", end);
    window.addEventListener("resize", () => this.placePanel());
  }

  /** Put the panel at x, y inside the map area (it always stays fully on screen). */
  private movePanel(x: number, y: number) {
    const box = this.panel.offsetParent as HTMLElement | null;
    if (!box) return;
    const w = Math.min(this.panel.offsetWidth, box.clientWidth - 8), h = this.panel.offsetHeight;
    x = Math.max(4, Math.min(x, box.clientWidth - w - 4));
    y = Math.max(4, Math.min(y, box.clientHeight - h - 4));
    // Keep its width: on phones the panel is sized by left + right, which a move replaces.
    Object.assign(this.panel.style, { width: `${w}px`, left: `${x}px`, top: `${y}px`, right: "auto", bottom: "auto" });
  }

  /** Back where it was dragged to last time, or the default place (bottom right; bottom on phones). */
  private placePanel() {
    let at: [number, number] | null = null;
    try { at = JSON.parse(localStorage.getItem("lab-finds-panel") ?? "null"); } catch { /* no storage */ }
    if (at && !this.panel.hidden) this.movePanel(at[0], at[1]);
  }

  private renderPanel() {
    const nowY = new Date().getFullYear();
    const chips = <T extends string,>(cls: string, attr: string, items: [T, string][], extra = (_: T) => "") =>
      `<div class="fp-chips ${cls}" role="group">${items.map(([v, label]) =>
        `<button type="button" data-${attr}="${v}" aria-pressed="true">${extra(v)}${label}</button>`).join("")}</div>`;
    this.panel.innerHTML = `
      <div class="fp-head" title="Drag to move">
        <span class="fp-grip" aria-hidden="true">⠿</span><strong>Past finds</strong> <span class="fp-count" aria-live="polite"></span>
        <button type="button" class="fp-play" aria-label="Play through the years">▶ Play</button>
      </div>
      <div class="fp-row"><span class="fp-label">Years</span> <span class="fp-years"></span></div>
      <div class="fp-range">
        <input type="range" class="fp-from" min="${FIRST_YEAR - 1}" max="${nowY}" value="${this.from}" aria-label="From year">
        <input type="range" class="fp-to" min="${FIRST_YEAR - 1}" max="${nowY}" value="${this.to}" aria-label="To year">
      </div>
      <div class="fp-chips fp-months" role="group" aria-label="Months">
        <button type="button" data-m="0" aria-pressed="true">All</button>
        ${MONTHS.map((m, i) => `<button type="button" data-m="${i + 1}" aria-pressed="false">${m}</button>`).join("")}
      </div>
      ${chips("fp-locs", "l", LOCS.filter(([l]) => this.recs.some((r) => r.lq === l))
        .map(([l, label]) => [l, l === "blurred" && !this.full ? "Moved or blurred" : label] as [Loc, string]), (l) => `<i class="k ${l}"></i>`)}
      ${chips("fp-srcs", "s", SOURCES, (s) => `<i class="sq src-${s}"></i>`)}
      <details class="fp-sum"><summary>What we're collecting</summary><div class="fp-sum-body"></div></details>
      <details class="fp-more">
        <summary>More filters</summary>
        ${chips("fp-groups", "g", GROUPS, (g) => `<span class="sw" style="background:${COLOURS[g]}"></span>`)}
        ${chips("fp-grows", "gr", GROWS)}
        <div class="fp-chips fp-new" role="group" aria-label="Which records">
          <button type="button" data-n="0" aria-pressed="true">All records</button>
          <button type="button" data-n="1" aria-pressed="false">Only new (finds project, ${this.recs.filter((r) => r.new).length})</button>
        </div>
      </details>
      <p class="fp-note">${this.full ? "<b>Full version, this Mac only:</b> exact spots shown."
        : "Exact find spots are moved up to 1 km to keep them private."} Numbers on a mark = finds at that point. Records of what people saw: they say nothing about eating.</p>`;
    const from = this.panel.querySelector<HTMLInputElement>(".fp-from")!;
    const to = this.panel.querySelector<HTMLInputElement>(".fp-to")!;
    const onRange = (e: Event) => {
      this.stop();
      let a = Number(from.value), b = Number(to.value);
      if (a > b) { if (e.target === from) b = a; else a = b; from.value = String(a); to.value = String(b); }
      this.from = a; this.to = b; this.applyFilter();
    };
    from.addEventListener("input", onRange);
    to.addEventListener("input", onRange);
    this.panel.querySelector(".fp-months")!.addEventListener("click", (e) => {
      const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button");
      if (!b) return;
      const m = Number(b.dataset.m);
      if (m === 0) this.months.clear(); else if (this.months.has(m)) this.months.delete(m); else this.months.add(m);
      this.panel.querySelectorAll<HTMLButtonElement>(".fp-months button").forEach((x) =>
        x.setAttribute("aria-pressed", String(Number(x.dataset.m) === 0 ? this.months.size === 0 : this.months.has(Number(x.dataset.m)))));
      this.applyFilter();
    });
    // Chip rows: tap to turn one off or on (at least one stays on).
    const toggleRow = <T,>(sel: string, attr: string, set: Set<T>) =>
      this.panel.querySelector(sel)!.addEventListener("click", (e) => {
        const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button");
        if (!b) return;
        const v = b.dataset[attr] as T;
        if (set.has(v)) { if (set.size > 1) set.delete(v); } else set.add(v);
        b.setAttribute("aria-pressed", String(set.has(v)));
        this.applyFilter();
      });
    toggleRow(".fp-locs", "l", this.locs);
    toggleRow(".fp-srcs", "s", this.srcs);
    toggleRow(".fp-groups", "g", this.groups);
    toggleRow(".fp-grows", "gr", this.grows);
    this.panel.querySelector(".fp-new")!.addEventListener("click", (e) => {
      const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button");
      if (!b) return;
      this.onlyNew = b.dataset.n === "1";
      this.panel.querySelectorAll<HTMLButtonElement>(".fp-new button").forEach((x) =>
        x.setAttribute("aria-pressed", String((x.dataset.n === "1") === this.onlyNew)));
      this.applyFilter();
    });
    this.panel.querySelector(".fp-play")!.addEventListener("click", () => (this.timer ? this.stop() : this.play()));
    this.dragSetup();
    this.applyFilter();
  }

  /** Play: one year at a time, only years that have records for the chosen filters. */
  private play() {
    const btn = this.panel.querySelector<HTMLButtonElement>(".fp-play")!;
    const years = [...new Set(this.recs.filter((r) => r.year && r.year >= FIRST_YEAR && this.kept(r))
      .map((r) => r.year!))].sort((x, y) => x - y);
    if (!years.length) return;
    // Start where the slider starts; if one year is showing, carry on after it.
    const start = this.from === this.to ? this.to + 1 : this.from;
    let k = Math.max(0, years.findIndex((y) => y >= start));
    if (years[k] < start) k = 0;
    const step = () => {
      const y = years[k];
      this.from = this.to = y;
      this.panel.querySelector<HTMLInputElement>(".fp-from")!.value = String(y);
      this.panel.querySelector<HTMLInputElement>(".fp-to")!.value = String(y);
      this.applyFilter();
      if (++k >= years.length) this.stop();
    };
    btn.textContent = "❚❚ Stop"; btn.setAttribute("aria-label", "Stop playing");
    step();
    if (k < years.length) this.timer = window.setInterval(step, 1000);
  }

  private stop() {
    if (!this.timer) return;
    window.clearInterval(this.timer); this.timer = 0;
    const btn = this.panel.querySelector<HTMLButtonElement>(".fp-play");
    if (btn) { btn.textContent = "▶ Play"; btn.setAttribute("aria-label", "Play through the years"); }
  }

  /** Called by the map's tap handler first: true when a mark was tapped (then no square card opens). */
  tap(point: maplibregl.Point): boolean {
    if (!this.on || !this.map.getLayer(LAYER)) return false;
    const pad = 10;
    const hits = this.map.queryRenderedFeatures([[point.x - pad, point.y - pad], [point.x + pad, point.y + pad]], { layers: [LAYER] });
    if (!hits.length) { this.closeCard(); return false; }
    // Best-placed records first, newest first within that.
    const list = [...new Set(hits.flatMap((h) => this.stacks.get(String(h.properties!.k)) ?? []))].map((i) => this.recs[i])
      .sort((a, b) => LOC_RANK[b.lq as Loc] - LOC_RANK[a.lq as Loc] || (b.date ?? "").localeCompare(a.date ?? ""));
    if (list.length) this.show(list, 0);
    return true;
  }

  private show(list: Rec[], k: number) {
    const r = list[k];
    const httpsPhoto = r.photo && r.photo.url.startsWith("https://") ? r.photo : null;
    const within = r.acc_m ? ` within ${km(r.acc_m)} of the dot (shaded)` : "";
    const where = r.lq === "exact" ? `Exact spot (within ${km(r.acc_m ?? 0)})`
      : r.lq === "likely" ? "Likely exact spot (the source gave no accuracy, so not proven)"
      : r.moved ? "Somewhere within 1 km of the dot (moved on purpose to keep the find spot private)"
      : r.lq === "blurred" ? `Blurred on purpose by the source${r.acc_m ? ` (within about ${km(r.acc_m)})` : ""}`
      : r.lq === "km1" ? `Within about 1 km:${within || " accuracy not given"}`
      : r.lq === "village" ? `Near a named place: somewhere${within}`
      : r.acc_m ? `Rough area: somewhere${within}` : "Location accuracy not given";
    const name = r.pchk && (!r.name || !/\s/.test(r.name) && /^(Fungi|Basidiomycota|Ascomycota|Agaricomycetes)$/.test(r.name))
      ? "Mushroom (no species name)" : r.name ?? "Not named";
    const credit = r.moved ? `Source: ${esc(r.source)} (${esc(r.licence)}). Link and photo left out to keep the spot private.`
      : httpsPhoto ? esc(httpsPhoto.credit ?? `© ${r.observer ?? "unknown"} (${httpsPhoto.licence})`)
      : r.sg === "paper" ? `${esc(r.source.replace(/^Paper · /, ""))}${r.pg ? `, page ${esc(r.pg)}` : ""} · ${esc(r.licence)}`
      : `Record by ${esc(r.observer ?? "unknown")} · ${esc(r.licence)}`;
    const html = `
      ${httpsPhoto ? `<a href="${esc(r.link)}" target="_blank" rel="noopener"><img class="fp-photo" src="${esc(httpsPhoto.url)}" alt="Photo of ${esc(r.name)}" loading="lazy" referrerpolicy="no-referrer"></a>`
        : `<div class="fp-nophoto">${r.moved ? "No photo here (a photo can lead to the exact spot)" : r.has_photo ? "Photo only at the source (its licence does not allow showing it here)" : "No photo"}</div>`}
      ${r.new ? `<div class="fp-new-tag">New: added from the finds project</div>` : ""}
      <div class="fp-name"><em>${esc(name)}</em>${r.common ? ` <span>(${esc(r.common)})</span>` : ""}</div>
      <div class="fp-meta">${r.date || !r.season ? esc(fmtDate(r.date)) : `Season only: ${esc(r.season)} (no year given)`} · ${esc(r.kind)}</div>
      <div class="fp-meta">${esc(where)}${r.district ? ` · ${esc(r.district)}` : ""}</div>
      ${r.place ? `<div class="fp-meta">Place as written: “${esc(r.place)}”${r.alt ? `, about ${esc(r.alt)} m up` : ""}</div>` : ""}
      ${r.note ? `<div class="fp-meta">${esc(r.note[0].toUpperCase() + r.note.slice(1))}</div>` : ""}
      ${r.hosts ? `<div class="fp-meta">With: ${esc(r.hosts)}</div>` : r.hab ? `<div class="fp-meta">Habitat: ${esc(r.hab)}</div>` : ""}
      ${r.pchk ? `<div class="fp-meta">Photo checked: a mushroom, species not named</div>` : ""}
      ${r.idc ? `<div class="fp-meta">Name confidence: ${esc(r.idc)}</div>` : ""}
      <div class="fp-credit">${credit}</div>
      ${r.link ? `<div class="fp-links"><a href="${esc(r.link)}" target="_blank" rel="noopener">Open the original ${r.sg === "paper" ? "paper" : "record"} ↗</a></div>` : ""}
      ${list.length > 1 ? `<div class="fp-pager"><button type="button" data-k="${k - 1}" ${k === 0 ? "disabled" : ""} aria-label="Previous record">‹</button>
        <span>${k + 1} of ${list.length} here</span>
        <button type="button" data-k="${k + 1}" ${k === list.length - 1 ? "disabled" : ""} aria-label="Next record">›</button></div>` : ""}`;
    this.card.innerHTML = `<button type="button" class="fc-close" aria-label="Close the record">×</button>${html}`;
    this.card.hidden = false;
    this.card.querySelector(".fc-close")!.addEventListener("click", () => this.closeCard());
    this.card.querySelectorAll<HTMLButtonElement>(".fp-pager button").forEach((b) =>
      b.addEventListener("click", () => this.show(list, Number(b.dataset.k))));
    this.ring.setLngLat([r.lon, r.lat]).addTo(this.map);
    this.setArea(r);
  }
}

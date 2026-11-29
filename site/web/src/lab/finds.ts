// LAB ONLY (Job 1): "Past finds", public fungi records from iNaturalist and GBIF (data/finds.json,
// made by experiments/01-past-finds). A button on the map turns the layer on; a small panel filters
// by years, months and group, and can play through the years. Tapping a dot shows the record:
// photo (linked from its original address, never copied, only when its licence allows reuse),
// name, date, credit line and a link to the original record.
// Also the "Cyprus Mushroom Finds" project's records (museum specimens, DNA records, papers...), merged in by
// experiments/01-past-finds/merge_finds_project.py, with how sure each location is ("lq"):
// solid dot = exact spot (within 500 m); paler solid = likely exact (no accuracy value, not proven);
// ring = point within 5 km (e.g. a named village); faint thin ring = rough area; white dot with a ring =
// blurred on purpose by the source (kept blurred). Tapping a ring also shades the area the find could be in.
import * as maplibregl from "maplibre-gl";
import "../styles/finds.css";

type Group = "mushroom" | "lichen" | "other" | "unknown";
interface Rec {
  id: string; name: string | null; common: string | null; date: string | null; year: number | null; month: number | null;
  lat: number; lon: number; acc_m: number | null; loc: "good" | "rough" | "obscured"; group: Group; kind: string;
  source: string; link: string; observer: string | null; licence: string;
  photo: { url: string; licence: string; credit: string | null } | null; has_photo: boolean; district: string;
  lq: Loc; kg: Kind; grow: Grow; new?: boolean; note?: string; place?: string; idc?: string; pchk?: boolean;
  moved?: boolean;   // public copy only: a spot that could be exact, moved up to 1 km (make_public_finds.py)
}
type Loc = "exact" | "likely" | "near" | "rough" | "blurred";
type Kind = "photo" | "specimen";
type Grow = "tree" | "sapro" | "unsorted";

const COLOURS: Record<Group, string> = { mushroom: "#d6336c", lichen: "#1c7ed6", other: "#6741d9", unknown: "#868e96" };
const GROUPS: [Group, string][] = [["mushroom", "Mushrooms"], ["lichen", "Lichens"], ["other", "Other fungi"], ["unknown", "Not named"]];
const LOCS: [Loc, string][] = [["exact", "Exact spot"], ["likely", "Likely exact"], ["near", "Within 5 km"],
  ["rough", "Rough area"], ["blurred", "Blurred"]];
const KINDS: [Kind, string][] = [["photo", "Photo records"], ["specimen", "Museum, DNA, papers"]];
const GROWS: [Grow, string][] = [["tree", "With trees"], ["sapro", "On wood or dead matter"], ["unsorted", "Not sorted"]];
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const FIRST_YEAR = 1980;                       // older records (about 30) are kept in the "before" step of the slider
const LAYER = "finds-dot";
const AREA = "finds-area";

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

export class PastFinds {
  private recs: Rec[] = [];
  private on = false;
  private from = FIRST_YEAR - 1;               // FIRST_YEAR - 1 means "all years before FIRST_YEAR too"
  private to = new Date().getFullYear();
  private months = new Set<number>();          // empty = all months
  private groups = new Set<Group>(["mushroom", "lichen", "other", "unknown"]);
  private locs = new Set<Loc>(LOCS.map(([l]) => l));
  private kinds = new Set<Kind>(KINDS.map(([k]) => k));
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
    const show = r && r.acc_m && (r.lq === "near" || r.lq === "rough" || r.lq === "blurred" || r.moved);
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
        this.btn.dataset.tip = "Lab: public fungi records from iNaturalist and GBIF.";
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
    for (const id of [LAYER, AREA, AREA + "-line"])
      if (this.map.getLayer(id)) this.map.setLayoutProperty(id, "visibility", this.on ? "visible" : "none");
    if (!this.on) { this.stop(); this.closeCard(); }
    document.documentElement.classList.toggle("finds-on", this.on);
  }

  private addLayer() {
    const fc: GeoJSON.FeatureCollection = {
      type: "FeatureCollection",
      features: this.recs.map((r, i) => ({
        type: "Feature", id: i, geometry: { type: "Point", coordinates: [r.lon, r.lat] },
        properties: { i, g: r.group, lq: r.lq, k: r.kg, gr: r.grow, n: r.new ? 1 : 0, y: r.year ?? 0, m: r.month ?? 0 },
      })),
    };
    this.map.addSource("finds", { type: "geojson", data: fc });
    const colour: maplibregl.ExpressionSpecification = ["match", ["get", "g"],
      "mushroom", COLOURS.mushroom, "lichen", COLOURS.lichen, "other", COLOURS.other, COLOURS.unknown];
    // The tapped find's possible area (only for rings): shaded circle with a dashed edge, under the dots.
    this.map.addSource("finds-area", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    this.map.addLayer({ id: AREA, type: "fill", source: "finds-area", paint: { "fill-color": "#d6336c", "fill-opacity": 0.12 } });
    this.map.addLayer({ id: AREA + "-line", type: "line", source: "finds-area",
      paint: { "line-color": "#d6336c", "line-width": 2, "line-dasharray": [2, 2], "line-opacity": 0.8 } });
    const lq = (v: Record<Loc, number>) => ["match", ["get", "lq"], "exact", v.exact, "likely", v.likely, "near", v.near,
      "rough", v.rough, v.blurred] as unknown as maplibregl.ExpressionSpecification;
    this.map.addLayer({
      id: LAYER, type: "circle", source: "finds",
      layout: { "circle-sort-key": lq({ exact: 5, likely: 4, near: 3, blurred: 2, rough: 1 }) },
      paint: {
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, 4, 12, 6, 15, 8],
        "circle-color": ["case", ["==", ["get", "lq"], "blurred"], "#ffffff", colour],
        "circle-opacity": lq({ exact: 0.95, likely: 0.6, near: 0.15, rough: 0.06, blurred: 0.85 }),
        "circle-stroke-color": ["match", ["get", "lq"], ["exact", "likely"], "#ffffff", colour],
        "circle-stroke-width": lq({ exact: 1.5, likely: 1, near: 2, rough: 1.2, blurred: 2 }),
        "circle-stroke-opacity": lq({ exact: 1, likely: 1, near: 1, rough: 0.6, blurred: 1 }),
      },
    });
    this.applyFilter();
  }

  private filterExpr(): maplibregl.FilterSpecification {
    const all: unknown[] = ["all", ["in", ["get", "g"], ["literal", [...this.groups]]],
      ["in", ["get", "lq"], ["literal", [...this.locs]]], ["in", ["get", "k"], ["literal", [...this.kinds]]],
      ["in", ["get", "gr"], ["literal", [...this.grows]]]];
    if (this.onlyNew) all.push(["==", ["get", "n"], 1]);
    if (this.from >= FIRST_YEAR) all.push([">=", ["get", "y"], this.from]);
    if (this.to < new Date().getFullYear()) all.push(["<=", ["get", "y"], this.to], [">", ["get", "y"], 0]);
    if (this.months.size) all.push(["in", ["get", "m"], ["literal", [...this.months]]]);
    return all as maplibregl.FilterSpecification;
  }

  /** Every filter except the years (the Play button steps through the years itself). */
  private kept(r: Rec) {
    return this.groups.has(r.group) && this.locs.has(r.lq) && this.kinds.has(r.kg) && this.grows.has(r.grow)
      && (!this.onlyNew || !!r.new) && (!this.months.size || this.months.has(r.month ?? 0));
  }

  private shown(r: Rec) {
    if (!this.kept(r)) return false;
    if (this.from >= FIRST_YEAR && (r.year ?? 0) < this.from) return false;
    if (this.to < new Date().getFullYear() && (!r.year || r.year > this.to)) return false;
    return true;
  }

  private applyFilter() {
    if (this.map.getLayer(LAYER)) this.map.setFilter(LAYER, this.filterExpr());
    const n = this.recs.filter((r) => this.shown(r)).length;
    const c = this.panel.querySelector(".fp-count");
    if (c) c.textContent = `${n.toLocaleString("en")} of ${this.recs.length.toLocaleString("en")} records`;
    const yl = this.panel.querySelector(".fp-years");
    if (yl) yl.textContent = this.from === this.to ? String(this.from)
      : `${this.from < FIRST_YEAR ? `before ${FIRST_YEAR}` : this.from} – ${this.to}`;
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
      <div class="fp-chips fp-groups" role="group" aria-label="Groups">
        ${GROUPS.map(([g, label]) => `<button type="button" data-g="${g}" aria-pressed="true"><span class="sw" style="background:${COLOURS[g]}"></span>${label}</button>`).join("")}
      </div>
      <div class="fp-chips fp-locs" role="group" aria-label="How exact the location is">
        ${LOCS.filter(([l]) => this.recs.some((r) => r.lq === l)).map(([l, label]) => [l, l === "blurred" && !this.full ? "Moved or blurred" : label])
          .map(([l, label]) => `<button type="button" data-l="${l}" aria-pressed="true"><i class="k ${l}"></i>${label}</button>`).join("")}
      </div>
      <details class="fp-more">
        <summary>More filters</summary>
        <div class="fp-chips fp-kinds" role="group" aria-label="Kind of record">
          ${KINDS.map(([k, label]) => `<button type="button" data-k="${k}" aria-pressed="true">${label}</button>`).join("")}
        </div>
        <div class="fp-chips fp-grows" role="group" aria-label="How the mushroom grows">
          ${GROWS.map(([g, label]) => `<button type="button" data-gr="${g}" aria-pressed="true">${label}</button>`).join("")}
        </div>
        <div class="fp-chips fp-new" role="group" aria-label="Which records">
          <button type="button" data-n="0" aria-pressed="true">All records</button>
          <button type="button" data-n="1" aria-pressed="false">Only new (finds project, ${this.recs.filter((r) => r.new).length})</button>
        </div>
      </details>
      <p class="fp-note">${this.full ? "<b>Full version, this Mac only:</b> exact spots shown."
        : "Exact find spots are moved up to 1 km to keep them private."} Public records of what people saw. A record says nothing about eating.</p>`;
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
    this.panel.querySelector(".fp-groups")!.addEventListener("click", (e) => {
      const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button");
      if (!b) return;
      const g = b.dataset.g as Group;
      if (this.groups.has(g)) { if (this.groups.size > 1) this.groups.delete(g); } else this.groups.add(g);
      b.setAttribute("aria-pressed", String(this.groups.has(g)));
      this.applyFilter();
    });
    // Location, kind and growth chips: tap to turn one off or on (at least one stays on).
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
    toggleRow(".fp-kinds", "k", this.kinds);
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

  /** Play: one year at a time, only years that have records for the chosen groups and months. */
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

  /** Called by the map's tap handler first: true when a dot was tapped (then no square card opens). */
  tap(point: maplibregl.Point): boolean {
    if (!this.on || !this.map.getLayer(LAYER)) return false;
    const pad = 10;
    const hits = this.map.queryRenderedFeatures([[point.x - pad, point.y - pad], [point.x + pad, point.y + pad]], { layers: [LAYER] });
    if (!hits.length) { this.closeCard(); return false; }
    const list = [...new Set(hits.map((h) => Number(h.properties!.i)))].map((i) => this.recs[i])
      .sort((a, b) => (b.date ?? "").localeCompare(a.date ?? ""));
    this.show(list, 0);
    return true;
  }

  private show(list: Rec[], k: number) {
    const r = list[k];
    const httpsPhoto = r.photo && r.photo.url.startsWith("https://") ? r.photo : null;
    const where = r.lq === "exact" ? `Exact spot (within ${km(r.acc_m ?? 0)})`
      : r.lq === "likely" ? "Likely exact spot (the source gave no accuracy, so not proven)"
      : r.moved ? "Somewhere within 1 km of the dot (moved on purpose to keep the find spot private)"
      : r.lq === "blurred" ? `Blurred on purpose by the source${r.acc_m ? ` (within about ${km(r.acc_m)})` : ""}`
      : r.acc_m ? `${r.lq === "near" ? "Somewhere" : "Rough area: somewhere"} within ${km(r.acc_m)} of the dot (shaded)`
      : "Location accuracy not given";
    const name = r.pchk && (!r.name || !/\s/.test(r.name) && /^(Fungi|Basidiomycota|Ascomycota|Agaricomycetes)$/.test(r.name))
      ? "Mushroom (no species name)" : r.name ?? "Not named";
    const date = r.date ? new Date(r.date + (r.date.length === 7 ? "-01" : "")).toLocaleDateString("en-GB",
      r.date.length === 7 ? { month: "long", year: "numeric" } : { day: "numeric", month: "short", year: "numeric" }) : "Date not given";
    const credit = r.moved ? `Source: ${esc(r.source)} (${esc(r.licence)}). Link and photo left out to keep the spot private.`
      : httpsPhoto ? esc(httpsPhoto.credit ?? `© ${r.observer ?? "unknown"} (${httpsPhoto.licence})`)
      : `Record by ${esc(r.observer ?? "unknown")} · ${esc(r.licence)}`;
    const html = `
      ${httpsPhoto ? `<a href="${esc(r.link)}" target="_blank" rel="noopener"><img class="fp-photo" src="${esc(httpsPhoto.url)}" alt="Photo of ${esc(r.name)}" loading="lazy" referrerpolicy="no-referrer"></a>`
        : `<div class="fp-nophoto">${r.moved ? "No photo here (a photo can lead to the exact spot)" : r.has_photo ? "Photo only at the source (its licence does not allow showing it here)" : "No photo"}</div>`}
      ${r.new ? `<div class="fp-new-tag">New: added from the finds project</div>` : ""}
      <div class="fp-name"><em>${esc(name)}</em>${r.common ? ` <span>(${esc(r.common)})</span>` : ""}</div>
      <div class="fp-meta">${esc(date)} · ${esc(r.kind)}</div>
      <div class="fp-meta">${esc(where)} · ${esc(r.district)}</div>
      ${r.place ? `<div class="fp-meta">Place as written: “${esc(r.place)}”</div>` : ""}
      ${r.note ? `<div class="fp-meta">${esc(r.note[0].toUpperCase() + r.note.slice(1))}</div>` : ""}
      ${r.pchk ? `<div class="fp-meta">Photo checked: a mushroom, species not named</div>` : ""}
      ${r.idc ? `<div class="fp-meta">Name confidence: ${esc(r.idc)}</div>` : ""}
      <div class="fp-credit">${credit}</div>
      ${r.link ? `<div class="fp-links"><a href="${esc(r.link)}" target="_blank" rel="noopener">Open the original record (${esc(r.source)}) ↗</a></div>` : ""}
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

// LAB ONLY (tree-mix test): flick between the OLD 2018 forest data and the NEW 2025 tree map.
// The zoom picks the square size, the switch picks the data; both sizes change together:
//   zoomed out: today's 250 m score.  Old = the lab map as it is (cells.pmtiles, 2018 forest + 15% pine squares);
//               New = the same score code and weather on the new tree layer (data/lab_cells_new.pmtiles).
//   zoomed in:  50 m tree patches.    Old = data/lab_trees50_2018.pmtiles (2018 forest type);
//               New = data/lab_trees50.pmtiles (2025 tree map).  Same colours for both.
// Made by experiments/tree-mix/export_score_new.py and export_web.py [--old]. Not part of the score; nothing live.
import * as maplibregl from "maplibre-gl";
import { SCORE_STOPS } from "../map/layers";
import { labNotes } from "./notes";

type Version = "old" | "new";
const CELLS = "lab-cells-new", PIC: Record<Version, string> = { old: "lab-trees50-old", new: "lab-trees50-new" };
/** From this zoom the 50 m tree patches show (they fade in from 11.3, while the 250 m colour fades out). */
const FROM = 11.3;
/** Credits the 2025 tree map's licences ask for (shown in the map's credits while it is on). */
const SOURCES = "Trees 2025 (lab): contains modified Copernicus Sentinel data 2025 · © EU, Copernicus Land Monitoring Service 2024 (EEA) · "
  + "Meta &amp; WRI Canopy Height v2 (CC BY 4.0) · Copernicus WorldDEM-30 · GBIF.org (CC0 / CC BY)";
const n = (x: number) => x.toLocaleString("en-GB");

export interface TreeUrls { new50: string; old50: string; newCells: string; newInfo: string; }

export class TreeSwitch {
  private on = false;
  private loaded = false;
  private version: Version = "old";
  private btn!: HTMLButtonElement;
  private note: HTMLElement;
  private hint: HTMLElement;
  private cellsOpacity: unknown = null;        // the 250 m colour's own fading, kept to put back
  private heatWas: "visible" | "none" | null = null;        // the 50 m heat map, hidden while this is on

  constructor(private map: maplibregl.Map, private urls: TreeUrls, stage: HTMLElement) {
    const grad = `linear-gradient(90deg, ${SCORE_STOPS.map(([v, c]) => `${c} ${v}%`).join(", ")})`;
    this.note = document.createElement("div");
    this.note.className = "lab-note trees-note";
    this.note.hidden = true;
    this.note.innerHTML = `<strong><span class="trees-sw" aria-hidden="true"></span>Lab: old vs new trees</strong>
      <div class="areas-months trees-ver" role="group" aria-label="Tree data">
        <button type="button" data-v="old" aria-pressed="true">Old trees (2018)</button>
        <button type="button" data-v="new" aria-pressed="false">New trees (2025)</button></div>
      <span class="trees-count"></span>
      <span><b>Zoomed out:</b> today's score (250 m)</span>
      <div class="areas-bar trees-bar" style="background:${grad}" aria-hidden="true"></div>
      <div class="areas-scale trees-more"><span>Poor</span><span>Very good</span></div>
      <span><b>Zoomed in:</b> <b>likely</b> trees (50 m)</span>
      <ul class="trees-key">
        <li><i style="background:#1f7a3a"></i>Pine</li>
        <li><i style="background:#e08a1c"></i>Oak</li>
        <li><i style="background:#6b7fa8"></i>Other</li>
        <li><i style="background:#f3efe6"></i>None</li>
      </ul>
      <span class="trees-what trees-more"></span>
      <span class="trees-hint"><b>Zoom in</b> to see the trees.</span>`;
    labNotes(stage).append(this.note);
    this.hint = this.note.querySelector(".trees-hint")!;
    this.note.querySelector(".trees-ver")!.addEventListener("click", (e) => {
      const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button");
      if (!b) return;
      this.version = b.dataset.v as Version;
      this.note.querySelectorAll<HTMLButtonElement>(".trees-ver button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      this.apply();
    });
    map.on("zoom", () => { if (this.on) this.hintUpdate(); });
    // the rain replay hides the score squares: hide the new ones too, and bring them back after
    map.on("styledata", () => { if (this.on && this.loaded) this.syncReplay(); });
    fetch(urls.newInfo).then((r) => r.json()).then((i) => {
      this.counts = i;
      this.text();
    }).catch(() => undefined);
  }

  private counts: { old_squares: number; new_squares: number; only_old: number; only_new: number } | null = null;

  control(): maplibregl.IControl {
    return {
      onAdd: () => {
        const div = document.createElement("div");
        div.className = "maplibregl-ctrl maplibregl-ctrl-group";
        this.btn = document.createElement("button");
        this.btn.type = "button";
        this.btn.className = "ctrl-finds ctrl-trees";
        this.btn.innerHTML = `<span class="trees-sw" aria-hidden="true"></span><span>Old vs new trees</span>`;
        this.btn.setAttribute("aria-pressed", "false");
        this.btn.dataset.tip = "Lab: switch between the 2018 forest data and the 2025 tree map.";
        this.btn.addEventListener("click", () => this.toggle());
        div.append(this.btn);
        return div;
      },
      onRemove: () => this.btn.parentElement?.remove(),
    };
  }

  private text() {
    const c = this.counts;
    const what = this.note.querySelector(".trees-what")!;
    const count = this.note.querySelector(".trees-count")!;
    if (this.version === "old") {
      what.textContent = "2018 forest data (+ lab 15% pine squares). Close up: ground labelled forest.";
      count.innerHTML = c ? `<b>${n(c.old_squares)}</b> forest squares` : "";
    } else {
      what.textContent = "2025 tree map, 15%+ tree cover. Same score where both have forest. Close up: tree canopy; paler = fewer trees or less sure.";
      count.innerHTML = c ? `<b>${n(c.new_squares)}</b> forest squares · ${n(c.only_old)} gone · ${n(c.only_new)} added` : "";
    }
  }

  private hintUpdate() {
    this.hint.hidden = this.map.getZoom() >= FROM + 0.5;
  }

  private toggle() {
    this.on = !this.on;
    this.btn.setAttribute("aria-pressed", String(this.on));
    this.btn.classList.toggle("on", this.on);
    this.note.hidden = !this.on;
    this.hintUpdate();
    if (this.on && !this.loaded) {
      // a tap before the map has finished loading: add the layers once it has
      if (this.map.isStyleLoaded()) this.addLayers(); else { this.map.once("load", () => { this.addLayers(); this.apply(); }); return; }
    }
    this.apply();
  }

  private set(id: string, prop: "visibility", v: "visible" | "none") {
    if (this.map.getLayer(id) && this.map.getLayoutProperty(id, prop) !== v) this.map.setLayoutProperty(id, prop, v);
  }

  /** Show the chosen version at both sizes (or put the map back as it was when switched off). */
  private apply() {
    if (!this.loaded) return;
    const m = this.map;
    const showNew = this.on && this.version === "new";
    // 250 m: the new squares on top, the old colour made clear (it stays there for taps)
    if (this.cellsOpacity === null) this.cellsOpacity = m.getPaintProperty("cells-fill", "fill-opacity") ?? 0.7;
    m.setPaintProperty("cells-fill", "fill-opacity", (showNew ? 0 : this.cellsOpacity) as maplibregl.DataDrivenPropertyValueSpecification<number>);
    if (showNew) {
      m.setPaintProperty(CELLS, "fill-color", m.getPaintProperty("cells-fill", "fill-color") as maplibregl.DataDrivenPropertyValueSpecification<string>);
      m.setPaintProperty(CELLS, "fill-opacity", this.cellsOpacity as maplibregl.DataDrivenPropertyValueSpecification<number>);
    }
    this.syncReplay();
    // 50 m: the chosen tree picture instead of the 50 m heat map
    this.set(PIC.old, "visibility", this.on && this.version === "old" ? "visible" : "none");
    this.set(PIC.new, "visibility", showNew ? "visible" : "none");
    if (m.getLayer("heat50")) {
      if (this.on) {
        if (this.heatWas === null) this.heatWas = (m.getLayoutProperty("heat50", "visibility") as "visible" | "none") ?? "visible";
        this.set("heat50", "visibility", "none");
      } else if (this.heatWas !== null) {
        this.set("heat50", "visibility", this.heatWas);
        this.heatWas = null;
      }
    }
    this.text();
  }

  private syncReplay() {
    const replay = this.map.getLayoutProperty("cells-fill", "visibility") === "none";
    this.set(CELLS, "visibility", this.on && this.version === "new" && !replay ? "visible" : "none");
  }

  private addLayers() {
    this.loaded = true;
    const m = this.map;
    m.addSource(CELLS, { type: "vector", url: `pmtiles://${this.urls.newCells}` });
    m.addSource(PIC.old, { type: "raster", url: `pmtiles://${this.urls.old50}`, tileSize: 256 });
    m.addSource(PIC.new, { type: "raster", url: `pmtiles://${this.urls.new50}`, tileSize: 256, attribution: SOURCES });
    // the new 250 m squares right above the old ones; the tree pictures above both, under the find dots
    const afterCells = ["terrain-detail", "heat50"].find((id) => m.getLayer(id));
    m.addLayer({ id: CELLS, type: "fill", source: CELLS, "source-layer": "cells", layout: { visibility: "none" },
      paint: { "fill-color": "#000", "fill-antialias": false } }, afterCells);
    const dots = ["lab-year-dot", "finds-dot"].find((id) => m.getLayer(id));
    for (const v of ["old", "new"] as Version[]) {
      m.addLayer({ id: PIC[v], type: "raster", source: PIC[v], minzoom: FROM, layout: { visibility: "none" },
        paint: { "raster-resampling": "nearest", "raster-fade-duration": 0,
          "raster-opacity": ["interpolate", ["linear"], ["zoom"], FROM, 0, FROM + 0.8, 1] } }, dots);
    }
  }
}

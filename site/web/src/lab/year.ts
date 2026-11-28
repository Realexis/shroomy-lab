// LAB ONLY (typical-year test): step through one simulated year in two-week windows.
// Colours = the map's score for that window, averaged over its days, with last year's weather
// (Sep 2025 - Aug 2026). Dots = every usable find from ANY year that fell in the same window.
// Made by experiments/typical-year/export_web.py -> data/lab_year.pmtiles (l0..l23 live, b0..b23 lab)
// and data/lab_year_finds.geojson. Window 0 = 1-14 Sep.
import * as maplibregl from "maplibre-gl";
import { SCORE_STOPS } from "../map/layers";
import { labNotes } from "./notes";

const SRC = "lab-year", FILL = "lab-year-fill", FSRC = "lab-year-finds", DOT = "lab-year-dot";
const MON = ["Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"];
const LAST = [30, 31, 30, 31, 31, 28, 31, 30, 31, 30, 31, 31];
const LABELS = MON.flatMap((m, i) => [`1–14 ${m}`, `15–${LAST[i]} ${m}`]);
const WINTER = (k: number) => k >= 4 && k <= 9;              // Nov - Jan: the windows that matter most

export class TypicalYear {
  private on = false;
  private loaded = false;
  private btn!: HTMLButtonElement;
  private note: HTMLElement;
  private k: number;
  private version: "b" | "l" = "b";
  private timer: number | undefined;

  constructor(private map: maplibregl.Map, private url: string, private findsUrl: string, stage: HTMLElement) {
    const now = new Date();
    this.k = ((now.getMonth() + 12 - 8) % 12) * 2 + (now.getDate() > 14 ? 1 : 0);
    const grad = `linear-gradient(90deg, ${SCORE_STOPS.map(([v, c]) => `${c} ${v}%`).join(", ")})`;
    this.note = document.createElement("div");
    this.note.className = "lab-note year-note";
    this.note.hidden = true;
    this.note.innerHTML = `<strong>Lab test: a typical year</strong>
      <span>Score with <b>last year's weather</b> (Sep 2025 – Aug 2026). Dots = finds from <b>any year</b> in the same two weeks.</span>
      <div class="year-row"><button type="button" class="year-play" aria-label="Play through the year">▶</button>
        <strong class="year-label" aria-live="polite"></strong></div>
      <input class="year-slider" type="range" min="0" max="23" step="1" value="${this.k}" aria-label="Two-week window">
      <div class="areas-months year-ver" role="group" aria-label="Score">
        <button type="button" data-v="l" aria-pressed="false">Live score</button>
        <button type="button" data-v="b" aria-pressed="true">Lab score</button></div>
      <div class="areas-bar" style="background:${grad}" aria-hidden="true"></div>
      <div class="areas-scale"><span>0</span><span>Score</span><span>100</span></div>`;
    labNotes(stage).append(this.note);
    const slider = this.note.querySelector<HTMLInputElement>(".year-slider")!;
    slider.addEventListener("input", () => { this.stop(); this.k = Number(slider.value); this.paint(); });
    this.note.querySelector(".year-play")!.addEventListener("click", () => (this.timer ? this.stop() : this.play()));
    this.note.querySelector(".year-ver")!.addEventListener("click", (e) => {
      const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button");
      if (!b) return;
      this.version = b.dataset.v as "b" | "l";
      this.note.querySelectorAll<HTMLButtonElement>(".year-ver button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      this.paint();
    });
  }

  control(): maplibregl.IControl {
    return {
      onAdd: () => {
        const div = document.createElement("div");
        div.className = "maplibregl-ctrl maplibregl-ctrl-group";
        this.btn = document.createElement("button");
        this.btn.type = "button";
        this.btn.className = "ctrl-finds ctrl-year";
        this.btn.innerHTML = `<span class="areas-sw" aria-hidden="true"></span><span>Typical year</span>`;
        this.btn.setAttribute("aria-pressed", "false");
        this.btn.dataset.tip = "Lab test: one year in two-week steps, with finds from every year on top.";
        this.btn.addEventListener("click", () => this.toggle());
        div.append(this.btn);
        return div;
      },
      onRemove: () => this.btn.parentElement?.remove(),
    };
  }

  private play() {
    this.note.querySelector(".year-play")!.textContent = "❚❚";
    this.timer = window.setInterval(() => { this.k = (this.k + 1) % 24; this.paint(); }, 1400);
  }

  private stop() {
    if (this.timer) window.clearInterval(this.timer);
    this.timer = undefined;
    this.note.querySelector(".year-play")!.textContent = "▶";
  }

  private paint() {
    this.note.querySelector<HTMLInputElement>(".year-slider")!.value = String(this.k);
    this.note.querySelector(".year-label")!.textContent = `${LABELS[this.k]}${WINTER(this.k) ? " · winter (main season)" : ""}`;
    if (!this.map.getLayer(FILL)) return;
    const v = ["to-number", ["get", `${this.version}${this.k}`], 0];
    this.map.setPaintProperty(FILL, "fill-color", ["interpolate", ["linear"], v, ...SCORE_STOPS.flat()] as unknown as maplibregl.ExpressionSpecification);
    this.map.setPaintProperty(FILL, "fill-opacity", ["interpolate", ["linear"], v, 0, 0.15, 20, 0.6, 60, 0.85, 100, 0.95] as unknown as maplibregl.ExpressionSpecification);
    this.map.setFilter(DOT, ["==", ["get", "w"], this.k]);
  }

  private toggle() {
    this.on = !this.on;
    this.btn.setAttribute("aria-pressed", String(this.on));
    this.btn.classList.toggle("on", this.on);
    this.note.hidden = !this.on;
    if (!this.on) this.stop();
    if (this.on && !this.loaded) {
      this.loaded = true;
      // a tap before the map has finished loading: add the layers once it has
      if (this.map.isStyleLoaded()) this.addLayers(); else this.map.once("load", () => { this.addLayers(); this.show(); });
    }
    this.show();
  }

  private show() {
    for (const id of [FILL, DOT]) if (this.map.getLayer(id)) this.map.setLayoutProperty(id, "visibility", this.on ? "visible" : "none");
    if (this.on) this.paint();
  }

  private addLayers() {
    {
      this.map.addSource(SRC, { type: "vector", url: `pmtiles://${this.url}` });
      this.map.addSource(FSRC, { type: "geojson", data: new URL(this.findsUrl, location.href).href });
      const before = ["lab-pine15-fill", "finds-dot"].find((id) => this.map.getLayer(id));
      this.map.addLayer({ id: FILL, type: "fill", source: SRC, "source-layer": "year", paint: { "fill-color": "#000" } }, before);
      this.map.addLayer({ id: DOT, type: "circle", source: FSRC, paint: {
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, 5, 13, 8],
        "circle-color": ["match", ["get", "grp"], "morels", "#b07cff", "#ffffff"],
        "circle-stroke-color": "#1b1b1b", "circle-stroke-width": 2 } });
    }
  }
}

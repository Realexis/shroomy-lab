// LAB ONLY (tree-mix test): the 2025 tree map close up, in 50 m patches (data/lab_trees50.pmtiles,
// made by experiments/tree-mix/export_web.py from the 10 m "Likely tree mix" map).
// Zoomed out the map shows the 250 m score as always; zoomed in, this picture shows where the pine,
// oak and other trees are inside each square. Picture only: it is not part of the score.
import * as maplibregl from "maplibre-gl";
import { labNotes } from "./notes";

const SRC = "lab-trees50", LAYER = "lab-trees50";
/** From this zoom the tree patches show (they fade in from 11.3). */
const FROM = 11.3;
/** Credits the tree map's licences ask for (shown in the map's credits while the layer is on). */
const SOURCES = "Trees (lab): contains modified Copernicus Sentinel data 2025 · © EU, Copernicus Land Monitoring Service 2024 (EEA) · "
  + "Meta &amp; WRI Canopy Height v2 (CC BY 4.0) · Copernicus WorldDEM-30 · GBIF.org (CC0 / CC BY)";

export class Trees50 {
  private on = false;
  private loaded = false;
  private btn!: HTMLButtonElement;
  private note: HTMLElement;
  private hint: HTMLElement;

  constructor(private map: maplibregl.Map, private url: string, stage: HTMLElement) {
    this.note = document.createElement("div");
    this.note.className = "lab-note trees-note";
    this.note.hidden = true;
    this.note.innerHTML = `<strong><span class="trees-sw" aria-hidden="true"></span>Lab test: trees close up (2025)</strong>
      <span><b>Likely</b> trees in 50 m patches, from satellites. Not part of the score.</span>
      <ul class="trees-key">
        <li><i style="background:#1f7a3a"></i>Pine</li>
        <li><i style="background:#e08a1c"></i>Oak (often hidden under pine)</li>
        <li><i style="background:#6b7fa8"></i>Other trees</li>
        <li><i style="background:#f3efe6"></i>No trees</li>
      </ul>
      <span>Mixed colour = mixed trees. Paler = fewer trees or less sure.</span>
      <span class="trees-hint"><b>Zoom in</b> to see the trees.</span>`;
    labNotes(stage).append(this.note);
    this.hint = this.note.querySelector(".trees-hint")!;
    map.on("zoom", () => { if (this.on) this.hintUpdate(); });
  }

  control(): maplibregl.IControl {
    return {
      onAdd: () => {
        const div = document.createElement("div");
        div.className = "maplibregl-ctrl maplibregl-ctrl-group";
        this.btn = document.createElement("button");
        this.btn.type = "button";
        this.btn.className = "ctrl-finds ctrl-trees";
        this.btn.innerHTML = `<span class="trees-sw" aria-hidden="true"></span><span>Trees 50 m</span>`;
        this.btn.setAttribute("aria-pressed", "false");
        this.btn.dataset.tip = "Lab test: pine, oak and other trees in 50 m patches (zoom in).";
        this.btn.addEventListener("click", () => this.toggle());
        div.append(this.btn);
        return div;
      },
      onRemove: () => this.btn.parentElement?.remove(),
    };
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
      this.loaded = true;
      // a tap before the map has finished loading: add the layer once it has
      if (this.map.isStyleLoaded()) this.addLayer(); else this.map.once("load", () => { this.addLayer(); this.show(); });
    }
    this.show();
  }

  private show() {
    if (this.map.getLayer(LAYER)) this.map.setLayoutProperty(LAYER, "visibility", this.on ? "visible" : "none");
  }

  private addLayer() {
    this.map.addSource(SRC, { type: "raster", url: `pmtiles://${this.url}`, tileSize: 256, attribution: SOURCES });
    const before = ["lab-year-dot", "finds-dot"].find((id) => this.map.getLayer(id));
    this.map.addLayer({ id: LAYER, type: "raster", source: SRC, minzoom: FROM,
      paint: { "raster-resampling": "nearest", "raster-fade-duration": 0,
        "raster-opacity": ["interpolate", ["linear"], ["zoom"], FROM, 0, FROM + 0.8, 1] } }, before);
  }
}

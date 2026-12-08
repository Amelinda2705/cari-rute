const MapView = (() => {
  const map = L.map("map", { zoomControl: true }).setView([-6.3608, 106.8272], 15);
  // Tile OSM publik diblokir untuk aplikasi yang di-deploy (kebijakan tile
  // usage). Pakai basemap Esri World Street Map yang bisa dipakai langsung.
  L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    {
      maxZoom: 19,
      attribution:
        'Tiles &copy; <a href="https://www.esri.com/">Esri</a> &mdash; Esri, HERE, Garmin, &copy; OpenStreetMap contributors',
    },
  ).addTo(map);
  const layer = L.layerGroup().addTo(map);
  const pts = [];

  const icon = (color, label, small) => L.divIcon({
    className: "",
    iconSize: small ? [12, 12] : [28, 28],
    iconAnchor: small ? [6, 6] : [14, 14],
    html: `<div style="width:100%;height:100%;border-radius:9999px;background:${color};border:2px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.4);color:#fff;font:600 12px Inter,sans-serif;display:grid;place-items:center">${small ? "" : label}</div>`,
  });

  return {
      clear() {
          layer.clearLayers();
          pts.length = 0;
      },
      line(latlngs, color, dashed = null) {
          L.polyline(latlngs, {
              color,
              weight: 5,
              opacity: 0.9,
              dashArray: dashed || null,
          }).addTo(layer);

          pts.push(...latlngs);
      },
      pin(latlng, label, color, tip, small) {
          const m = L.marker(latlng, { icon: icon(color, label, small) }).addTo(
              layer,
          );
          if (tip) m.bindTooltip(tip);
          pts.push(latlng);
      },
      fit() {
          if (pts.length)
              map.fitBounds(L.latLngBounds(pts), { padding: [40, 40] });
      },
  };
})();

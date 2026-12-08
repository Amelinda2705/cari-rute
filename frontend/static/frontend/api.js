// All backend requests live here. No routing logic in the frontend.
const Api = (() => {
  const ERR = {
    "from and to are required": "Pilih lokasi asal dan tujuan.",
    "start_id and end_id are required": "Pilih halte asal dan tujuan.",
    "Building not found": "Gedung tidak ditemukan.",
    "Stop not found": "Halte tidak ditemukan.",
    "Invalid transport mode": "Moda transportasi tidak valid.",
    "Building node not available": "Data jalur untuk gedung ini belum tersedia.",
    "No direct Bikun route available": "Tidak ada Bikun langsung antara dua halte ini. Coba “Jalan + Bikun”.",
    "No Bikun route available": "Tidak ada rute Bikun untuk gedung ini.",
    "No efficient Bikun route available":
      "Rute ini lebih cepat ditempuh dengan jalan kaki, jadi Bikun tidak ditampilkan.",
    "No walking or Bikun path available": "Tidak ada jalur jalan kaki atau Bikun yang tersedia.",
  };

  async function get(path, params = {}) {
    const url = new URL(path, window.location.origin);
    Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, v));
    let res;
    try {
      res = await fetch(url);
    } catch {
      throw Object.assign(new Error("Tidak dapat terhubung ke server. Pastikan server Django berjalan."), { status: 0 });
    }
    let data = null;
    try { data = await res.json(); } catch { /* non-JSON body */ }
    if (!res.ok) {
      const raw = data && data.error;
      throw Object.assign(new Error(ERR[raw] || raw || `Permintaan gagal (${res.status}).`), { status: res.status });
    }
    return data;
  }

  return {
    buildings: () => get("/api/buildings"),
    bikunStops: () => get("/api/routing/bikun-stops/"),
    bikunTrip: (startId, endId, withGeometry = true) =>
      get("/api/routing/bikun-trip/", {
        start_id: startId,
        end_id: endId,
        ...(withGeometry ? {} : { geometry: 0 }),
      }),
    buildingRoute: (from, to, mode) => get("/api/routing/building-route/", { from, to, mode }),
    multimodal: (from, to) => get("/api/routing/multimodal-route/", { from, to }),
  };
})();

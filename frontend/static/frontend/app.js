(() => {
    const $ = (id) => document.getElementById(id);
    const esc = (s) =>
        String(s).replace(
            /[&<>"']/g,
            (c) =>
                ({
                    "&": "&amp;",
                    "<": "&lt;",
                    ">": "&gt;",
                    '"': "&quot;",
                    "'": "&#39;",
                })[c],
        );
    const ORANGE = "#D95A30",
        GREEN = "#2F6B4F";
    const st = {
        mode: "walking",
        buildings: [],
        stops: [],
        labels: new Map(),
        hasSearched: false,
    };

    const fmtDist = (m) =>
        m >= 1000
            ? (m / 1000).toFixed(1).replace(".", ",") + " km"
            : Math.round(m) + " m";
    const fmtMin = (m) => Math.max(1, Math.round(m));
    const rupiah = (n) => "Rp" + Number(n).toLocaleString("id-ID");

    /* ---------- result states ---------- */
    const view = (html) => {
        $("result").innerHTML = html;
    };
    const msg = (text, tone = "text-gray-500") =>
        view(
            `<p class="rounded-xl bg-gray-50 p-4 text-sm ${tone}">${esc(text)}</p>`,
        );
    const initial = () => msg("Pilih asal dan tujuan, lalu tekan “Cari rute”.");
    const loading = () =>
        view(
            `<p class="animate-pulse rounded-xl bg-gray-50 p-4 text-sm text-gray-500">Mencari rute…</p>`,
        );

    function card({ head, min, sub, rows = [], note, stopsList }) {
        const dl = rows
            .map(
                ([k, v]) =>
                    `<div class="flex justify-between gap-3"><dt class="text-gray-500">${esc(k)}</dt><dd class="text-right font-medium">${esc(v)}</dd></div>`,
            )
            .join("");
        const ol = stopsList
            ? `<ol class="mt-3 list-decimal space-y-1 pl-5 text-sm">${stopsList.map((s) => `<li>${esc(s)}</li>`).join("")}</ol>`
            : "";
        return view(`<div class="rounded-xl border border-forest/20 bg-mist p-4">
      <p class="text-sm font-semibold">${esc(head)}</p>
      <div class="mt-2 flex items-end gap-2"><span class="text-5xl font-semibold leading-none">${fmtMin(min)}</span><span class="pb-1 text-sm text-gray-600">menit</span>
        ${sub ? `<span class="ml-auto border-l border-forest/20 pl-3 text-lg font-medium">${esc(sub)}</span>` : ""}</div>
      <dl class="mt-3 space-y-1 text-sm">${dl}</dl>${ol}
      ${note ? `<p class="mt-3 text-xs text-gray-500">${esc(note)}</p>` : ""}</div>`);
    }

    /* ---------- data loading ---------- */
    const labelOf = (b, dup) => (dup ? `${b.name} (${b.code})` : b.name);
    function fillBuildings(list) {
        st.buildings = list;
        const counts = {};
        list.forEach((b) => (counts[b.name] = (counts[b.name] || 0) + 1));
        $("buildingList").innerHTML = "";
        list.forEach((b) => {
            const label = labelOf(b, counts[b.name] > 1);
            st.labels.set(label, b.code);
            $("buildingList").insertAdjacentHTML(
                "beforeend",
                `<option value="${esc(label)}">${esc(b.faculty || "")}</option>`,
            );
        });
    }
    const fillStops = (stops) => {
        st.stops = stops;
    };

    /* ---------- UI wiring ---------- */
    function applyMode() {
        document.querySelectorAll(".mode").forEach((b) => {
            const on = b.dataset.mode === st.mode;
            b.className = `mode rounded-lg px-1 py-2 transition-colors ${
                on
                    ? "bg-white font-semibold text-forest shadow-sm"
                    : "text-gray-600 hover:bg-white/70"
            }`;
        });
        MapView.clear();
        initial();
    }
    document.querySelectorAll(".mode").forEach((b) =>
        b.addEventListener("click", () => {
            st.mode = b.dataset.mode;
            applyMode();
            if (st.hasSearched) run();
        }),
    );
    $("swapB").addEventListener("click", () => {
        [$("from").value, $("to").value] = [$("to").value, $("from").value];
    });
    $("go").addEventListener("click", run);

    /* ---------- searches ---------- */
    const codeOf = (el) => st.labels.get(el.value.trim());
    const bld = (code) => st.buildings.find((b) => b.code === code);
    const ll = (o) => [o.lat, o.lng];

    async function runBuilding() {
        const from = codeOf($("from")),
            to = codeOf($("to"));
        if (!from || !to)
            return msg("Pilih gedung asal dan tujuan dari daftar saran.");
        if (from === to)
            return msg("Asal dan tujuan sama. Pilih gedung yang berbeda.");
        const d = await Api.buildingRoute(from, to, st.mode);
        if (!d.geometry || d.geometry.length < 2)
            return msg("Rute tidak tersedia untuk pasangan gedung ini.");

        const hasLegs =
            d.mode !== "walking" &&
            Array.isArray(d.start_walk_geometry) &&
            d.start_walk_geometry.length > 1;

        if (hasLegs) {
            if (d.start_walk_m > 1)
                MapView.line(d.start_walk_geometry, ORANGE, "2 8");
            MapView.line(d.road_geometry || d.geometry, GREEN);
            if (d.end_walk_m > 1)
                MapView.line(d.end_walk_geometry, ORANGE, "2 8");
        } else {
            MapView.line(d.geometry, ORANGE);
        }

        MapView.pin(ll(bld(from)), "A", GREEN, d.start);
        MapView.pin(ll(bld(to)), "B", ORANGE, d.destination);
        MapView.fit();
        const rows = [
            ["Dari", d.start],
            ["Ke", d.destination],
            [
                "Moda",
                { walking: "Jalan kaki", motor: "Motor", car: "Mobil" }[d.mode],
            ],
        ];
        if (hasLegs) {
            if (d.start_walk_m > 1)
                rows.push([
                    "Jalan kaki ke jalan",
                    `${fmtDist(d.start_walk_m)} · ${fmtMin(d.start_walk_min)} menit`,
                ]);
            rows.push([
                "Berkendara",
                `${fmtDist(d.road_m)} · ${fmtMin(d.road_min)} menit`,
            ]);
            if (d.end_walk_m > 1)
                rows.push([
                    "Jalan kaki ke gedung",
                    `${fmtDist(d.end_walk_m)} · ${fmtMin(d.end_walk_min)} menit`,
                ]);
        }
        if (d.mode === "motor" && d.cost > 0)
            rows.push(["Estimasi tarif ojek", rupiah(d.cost)]);
        if (d.recommend_walking)
            rows.push([
                "Alternatif jalan kaki",
                `${fmtDist(d.walking_distance_m)} · ${fmtMin(d.walking_min)} menit`,
            ]);
        card({
            head: "Rute",
            min: d.time_min,
            sub: fmtDist(d.dist_m),
            rows,
            note: d.recommend_walking
                ? "Rute kendaraan ini memutar. Untuk jarak ini, jalan kaki lebih cepat."
                : hasLegs
                  ? "Garis putus-putus adalah jalan kaki dari/ke gedung; garis penuh adalah rute kendaraan."
                  : null,
        });
    }

    /* ---------- Bikun tab: walking + Bikun journey ---------- */
    const humanize = (k) => {
        const s = k.replace(/_(minutes|m)$/, "").replace(/_/g, " ");
        return s.charAt(0).toUpperCase() + s.slice(1);
    };
    const fmtVal = (k, v) =>
        /_minutes$/.test(k)
            ? `${fmtMin(v)} menit`
            : /_m$/.test(k)
              ? fmtDist(v)
              : String(v);

    // Group the backend's estimate fields by segment, only when the field name makes it clear.
    function splitEstimate(e) {
        const out = { w1: [], w2: [], other: [] };
        Object.entries(e || {}).forEach(([k, v]) => {
            if (typeof v !== "number" || k === "total_minutes") return;
            const key = k.toLowerCase(),
                row = [humanize(k), fmtVal(k, v)];
            if (!key.includes("walk")) out.other.push(row);
            else if (/start|first|origin|board|depart|from/.test(key))
                out.w1.push(row);
            else if (/end|last|dest|alight|arriv|final/.test(key))
                out.w2.push(row);
            else out.other.push(row);
        });
        return out;
    }

    const seg = ({ color, dashed, title, rows = [], list }) => {
        const dl = rows
            .map(
                ([k, v]) =>
                    `<div class="flex justify-between gap-3"><dt class="text-gray-500">${esc(k)}</dt><dd class="text-right font-medium">${esc(v)}</dd></div>`,
            )
            .join("");
        const ol = list
            ? `<ol class="mt-2 list-decimal space-y-0.5 pl-5">${list.map((s) => `<li>${esc(s)}</li>`).join("")}</ol>`
            : "";
        return `<li class="rounded-lg bg-white p-3" style="border-left:4px ${dashed ? "dotted" : "solid"} ${color}">
      <p class="text-sm font-semibold">${esc(title)}</p>
      <dl class="mt-1 space-y-0.5 text-sm">${dl}</dl>${ol}</li>`;
    };

    async function runMulti() {
        st.hasSearched = true;
        const from = codeOf($("from")),
            to = codeOf($("to"));
        if (!from || !to)
            return msg("Pilih gedung asal dan tujuan dari daftar saran.");
        if (from === to)
            return msg("Asal dan tujuan sama. Pilih gedung yang berbeda.");
        const d = await Api.multimodal(from, to);
        if (!st.stops.length) {
            try {
                fillStops((await Api.bikunStops()).stops);
            } catch {
                /* optional */
            }
        }
        const s1 =
            st.stops.find((s) => s.id === d.start_stop_id) ||
            st.stops.find(
                (s) => s.name === d.start_stop && s.line === d.line,
            );
        const s2 =
            st.stops.find((s) => s.id === d.end_stop_id) ||
            st.stops.find(
                (s) => s.name === d.end_stop && s.line === d.line,
            );

        // Bikun leg detail from the existing bikun-trip endpoint (real backend data).
        let trip = null;
        if (s1 && s2) {
            try {
                trip = await Api.bikunTrip(s1.id, s2.id);
            } catch {
                /* keep multimodal result */
            }
        }
        const tripStops = trip
            ? trip.stops
                  .map((s) => st.stops.find((x) => x.id === s.id))
                  .filter(Boolean)
            : [];

        const A = ll(bld(from)),
            B = ll(bld(to));

        // 1. Jalan kaki: gedung asal -> halte naik
        if (d.start_walk_geometry?.length > 1) {
            MapView.line(d.start_walk_geometry, ORANGE, "2 8");
        }

        // 2. Bikun: halte naik -> halte turun
        if (d.bikun_geometry?.length > 1) {
            MapView.line(d.bikun_geometry, GREEN);
        }

        // 3. Jalan kaki: halte turun -> gedung tujuan
        if (d.end_walk_geometry?.length > 1) {
            MapView.line(d.end_walk_geometry, ORANGE, "2 8");
        }
        tripStops
            .slice(1, -1)
            .forEach((s) => MapView.pin(ll(s), "", GREEN, s.name, true));
        MapView.pin(A, "A", GREEN, d.start);
        if (s1) MapView.pin(ll(s1), "", GREEN, `Naik: ${s1.name}`, true);
        if (s2) MapView.pin(ll(s2), "", GREEN, `Turun: ${s2.name}`, true);
        MapView.pin(B, "B", ORANGE, d.destination);
        MapView.fit();

        const e = d.estimate || {},
            x = splitEstimate(e);
        const walkNote =
            d.walking_minutes && e.total_minutes > d.walking_minutes
                ? ` Jalan kaki langsung sekitar ${fmtMin(d.walking_minutes)} menit, jadi untuk rute ini jalan kaki lebih cepat.`
                : "";
        const bikunRows = [
            ["Jalur", d.line],
            ["Naik di", d.start_stop],
            ["Turun di", d.end_stop],
        ];
        if (trip)
            bikunRows.push(
                ["Jarak", fmtDist(trip.estimate.distance_m)],
                [
                    "Waktu di bus",
                    `${fmtMin(trip.estimate.travel_minutes)} menit`,
                ],
                [
                    "Waktu tunggu",
                    `${fmtMin(trip.estimate.waiting_minutes)} menit`,
                ],
            );

        view(`<div class="rounded-xl border border-forest/20 bg-mist p-4">
      <p class="text-sm font-semibold">Jalan kaki + Bikun</p>
      <div class="mt-2 flex items-end gap-2"><span class="text-5xl font-semibold leading-none">${fmtMin(e.total_minutes)}</span><span class="pb-1 text-sm text-gray-600">menit total</span></div>
      <ol class="mt-4 space-y-2">
        ${seg({ color: ORANGE, dashed: true, title: `1. Jalan kaki ke halte ${d.start_stop}`, rows: [["Dari", d.start], ...x.w1] })}
        ${seg({ color: GREEN, title: `2. Naik Bikun jalur ${d.line}`, rows: bikunRows, list: trip ? trip.stops.map((s) => s.name) : null })}
        ${seg({ color: ORANGE, dashed: true, title: `3. Jalan kaki ke ${d.destination}`, rows: [["Dari halte", d.end_stop], ...x.w2] })}
      </ol>
      ${x.other.length ? `<dl class="mt-3 space-y-1 text-sm">${x.other.map(([k, v]) => `<div class="flex justify-between gap-3"><dt class="text-gray-500">${esc(k)}</dt><dd class="font-medium">${esc(v)}</dd></div>`).join("")}</dl>` : ""}
      <p class="mt-3 text-xs text-gray-500">Garis oranye menunjukkan jalur jalan kaki. Garis hijau mengikuti jalur Bikun satu arah; bus bisa memutar melewati halte lain sebelum sampai tujuan.${esc(walkNote)}</p>
    </div>`);
    }

    async function run() {
        st.hasSearched = true;
        MapView.clear();
        loading();
        $("go").disabled = true;
        try {
            if (st.mode === "bikun") await runMulti();
            else await runBuilding();
        } catch (e) {
            msg(e.message, e.status === 404 ? "text-gray-600" : "text-red-700");
        } finally {
            $("go").disabled = false;
        }
    }

    /* ---------- init ---------- */
    applyMode();
    Api.buildings()
        .then(fillBuildings)
        .catch((e) =>
            msg("Gagal memuat daftar gedung: " + e.message, "text-red-700"),
        );
    Api.bikunStops()
        .then((d) => fillStops(d.stops))
        .catch(() => {});
})();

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
    const LINE_COLORS = { Biru: "#2563eb", Merah: "#dc2626" };
    const st = {
        mode: "walking",
        sub: "multi",
        buildings: [],
        options: [],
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
    const lineNames = { Biru: "Blue Line", Merah: "Red Line" };
    const lineBadge = (line) =>
        `<span class="mt-2 inline-flex shrink-0 items-center whitespace-nowrap rounded-full px-2 py-0.5 text-xs font-semibold text-white" style="background:${LINE_COLORS[line] || "#374151"}">${esc(lineNames[line] || line)}</span>`;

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
    // Di layar kecil hasil ada di bawah peta; geser sedikit supaya langsung terlihat.
    function revealResult() {
        if (!window.matchMedia("(max-width: 767px)").matches) return;
        window.requestAnimationFrame(() => {
            $("result").scrollIntoView({ behavior: "smooth", block: "start" });
        });
    }

    const MODE_BADGES = {
        walking: { label: "Jalan kaki", background: "#FFEDD5", color: "#9A3412" },
        motor: { label: "Motor", background: "#D1FAE5", color: "#065F46" },
        car: { label: "Mobil", background: "#DBEAFE", color: "#1E40AF" },
    };
    const modeBadge = (mode) => {
        const style = MODE_BADGES[mode] || MODE_BADGES.car;
        return `<span class="inline-flex shrink-0 items-center whitespace-nowrap rounded-full px-2 py-0.5 text-xs font-semibold text-white" style="background:${style.background};color:${style.color}">${esc(style.label)}</span>`;
    };
    function card({ head, mode, from, to, min, sub, rows = [], note, stopsList }) {
        const dl = rows
            .map(
                ([k, v]) =>
                    `<div class="flex justify-between gap-3"><dt class="shrink-0 text-gray-500">${esc(k)}</dt><dd class="min-w-0 break-words text-right font-medium">${esc(v)}</dd></div>`,
            )
            .join("");
        const ol = stopsList
            ? `<ol class="mt-3 list-decimal space-y-1 pl-5 text-sm">${stopsList.map((s) => `<li>${esc(s)}</li>`).join("")}</ol>`
            : "";
        return view(`<div class="rounded-xl border border-forest/20 bg-mist p-4">
      <div class="flex items-start justify-between gap-2">
        <div class="min-w-0">
          <p class="text-sm font-semibold">${esc(head)}</p>
          ${from && to ? `<p class="mt-1 truncate text-xs text-gray-500">${esc(from)} → ${esc(to)}</p>` : ""}
        </div>
        ${mode ? modeBadge(mode) : ""}
      </div>
      <div class="mt-3 flex items-end gap-2"><span class="text-5xl font-semibold leading-none">${fmtMin(min)}</span><span class="pb-1 text-sm text-gray-600">menit</span>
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
        st.labels.clear();
        st.options = list.map((b) => {
            const label = labelOf(b, counts[b.name] > 1);
            st.labels.set(label, b.code);
            return {
                label,
                building: b,
                search: normalize(`${label} ${b.code} ${b.faculty || ""}`),
            };
        });
        st.options.sort((a, b) => a.label.localeCompare(b.label, "id"));
    }
    const fillStops = (stops) => {
        st.stops = stops;
        fillStopSelects();
    };

    const stopById = (id) =>
        st.stops.find((s) => String(s.id) === String(id));

    function stopOptions(list, placeholder) {
        const groups = new Map();
        list.forEach((s) => {
            if (!groups.has(s.line)) groups.set(s.line, []);
            groups.get(s.line).push(s);
        });

        let html = `<option value="">${esc(placeholder)}</option>`;
        groups.forEach((stops, line) => {
            html += `<optgroup label="Jalur ${esc(line)}">`;
            stops.forEach((s) => {
                html += `<option value="${s.id}">${esc(s.name)}</option>`;
            });
            html += "</optgroup>";
        });
        return html;
    }

    // Tujuan hanya berisi halte pada jalur yang sama dengan halte asal.
    function refreshStopTo() {
        const start = stopById($("stopFrom").value);
        const current = $("stopTo").value;
        const list = start
            ? st.stops.filter(
                  (s) => s.line === start.line && s.id !== start.id,
              )
            : st.stops;
        $("stopTo").innerHTML = stopOptions(
            list,
            start
                ? `Pilih halte tujuan (jalur ${start.line})`
                : "Pilih halte tujuan",
        );
        if ([...$("stopTo").options].some((o) => o.value === current)) {
            $("stopTo").value = current;
        }
    }

    function fillStopSelects() {
        const from = $("stopFrom");
        const to = $("stopTo");
        const fromValue = from.value;
        const toValue = to.value;

        from.innerHTML = stopOptions(st.stops, "Pilih halte asal");
        if ([...from.options].some((o) => o.value === fromValue)) {
            from.value = fromValue;
        }
        refreshStopTo();
        if ([...to.options].some((o) => o.value === toValue)) {
            to.value = toValue;
        }
    }

    /* ---------- pencarian gedung (combobox sendiri) ---------- */
    const normalize = (s) =>
        String(s || "")
            .toLowerCase()
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .trim();

    const rankOptions = (query) => {
        if (!query) return st.options.slice();

        return st.options
            .filter((option) => option.search.includes(query))
            .map((option) => {
                const label = option.label.toLowerCase();
                const code = option.building.code.toLowerCase();
                let rank = 3; // cocok lewat fakultas saja
                if (label.startsWith(query)) rank = 0;
                else if (label.includes(query)) rank = 1;
                else if (code.includes(query)) rank = 2;
                return { option, rank };
            })
            .sort(
                (a, b) =>
                    a.rank - b.rank ||
                    a.option.label.localeCompare(b.option.label, "id"),
            )
            .map((entry) => entry.option);
    };

    function createCombobox(input, panel, nextInput) {
        let items = [];
        let active = -1;

        const close = () => {
            panel.hidden = true;
            input.setAttribute("aria-expanded", "false");
            input.removeAttribute("aria-activedescendant");
            active = -1;
        };

        const optionHtml = (option, index) => `
            <div
                role="option"
                id="${input.id}-opt-${index}"
                data-index="${index}"
                aria-selected="${index === active}"
                class="cursor-pointer px-3 py-2 text-sm hover:bg-gray-100"
            >
                <span class="block">${esc(option.label)}</span>
                ${option.building.faculty ? `<span class="block text-xs text-gray-500">${esc(option.building.faculty)}</span>` : ""}
            </div>`;

        const render = () => {
            const query = normalize(input.value);
            items = rankOptions(query).slice(0, 40);
            active = -1;

            panel.innerHTML = items.length
                ? items.map(optionHtml).join("")
                : `<p class="px-3 py-2 text-sm text-gray-500">${
                      st.options.length ? "Gedung tidak ditemukan." : "Memuat gedung…"
                  }</p>`;
            panel.hidden = false;
            input.setAttribute("aria-expanded", "true");
            input.removeAttribute("aria-activedescendant");
        };

        const highlight = () => {
            panel.querySelectorAll('[role="option"]').forEach((el, index) => {
                el.classList.toggle("bg-gray-100", index === active);
                el.setAttribute("aria-selected", String(index === active));
            });
            const current = panel.querySelector(`#${input.id}-opt-${active}`);
            if (current) {
                input.setAttribute("aria-activedescendant", current.id);
                current.scrollIntoView({ block: "nearest" });
            } else {
                input.removeAttribute("aria-activedescendant");
            }
        };

        const choose = (option) => {
            input.value = option.label;
            input.dataset.code = option.building.code;
            close();
            if (nextInput && !nextInput.value.trim()) nextInput.focus();
        };

        input.addEventListener("focus", () => {
            if (input.dataset.code) input.select();
            render();
        });
        input.addEventListener("click", render);

        input.addEventListener("input", () => {
            delete input.dataset.code;
            render();
        });

        input.addEventListener("keydown", (event) => {
            if (event.key === "ArrowDown" || event.key === "ArrowUp") {
                event.preventDefault();
                if (panel.hidden) return render();
                if (!items.length) return;
                if (event.key === "ArrowDown") {
                    active = (active + 1) % items.length;
                } else {
                    active = active <= 0 ? items.length - 1 : active - 1;
                }
                highlight();
            } else if (event.key === "Enter" && !panel.hidden && active >= 0) {
                event.preventDefault();
                choose(items[active]);
            } else if (event.key === "Escape") {
                close();
            }
        });

        // Tahan fokus di input saat menekan opsi, lalu pilih pada event click.
        panel.addEventListener("mousedown", (event) => {
            if (event.target.closest('[role="option"]')) event.preventDefault();
        });

        panel.addEventListener("click", (event) => {
            const option = event.target.closest('[role="option"]');
            if (!option) return;
            choose(items[Number(option.dataset.index)]);
        });

        input.addEventListener("blur", () => {
            window.setTimeout(() => {
                close();
                if (!input.dataset.code) {
                    // Tetap terima kalau pengguna mengetik/menempel nama persis.
                    const exact = st.options.find(
                        (option) => option.label === input.value.trim(),
                    );
                    if (exact) input.dataset.code = exact.building.code;
                }
            }, 120);
        });
    }

    /* ---------- UI wiring ---------- */
    function applyMode() {
        document.querySelectorAll(".mode").forEach((b) => {
            const on = b.dataset.mode === st.mode;
            b.className = `mode rounded-lg px-1 py-2 transition-colors ${
                on
                    ? "bg-white font-semibold text-forest shadow-sm"
                    : "text-gray-600 hover:bg-white/70"
            }`;
            b.setAttribute("aria-pressed", String(on));
        });
        document.querySelectorAll(".sub").forEach((b) => {
            const on = b.dataset.sub === st.sub;
            b.className = `sub rounded-lg border px-2 py-1.5 transition-colors ${
                on
                    ? "border-forest bg-forest text-white"
                    : "border-gray-200 bg-white text-gray-600 hover:bg-gray-50"
            }`;
            b.setAttribute("aria-pressed", String(on));
        });

        const bikun = st.mode === "bikun";
        const trip = bikun && st.sub === "trip";
        $("bikunSub").style.display = bikun ? "grid" : "none";
        $("buildingFields").style.display = trip ? "none" : "flex";
        $("stopFields").style.display = trip ? "flex" : "none";

        MapView.clear();
        initial();
    }
    document.querySelectorAll(".mode").forEach((b) =>
        b.addEventListener("click", () => {
            if (st.mode === b.dataset.mode) return;
            st.mode = b.dataset.mode;
            applyMode();
            if (st.hasSearched) run();
        }),
    );
    document.querySelectorAll(".sub").forEach((b) =>
        b.addEventListener("click", () => {
            if (st.sub === b.dataset.sub) return;
            st.sub = b.dataset.sub;
            applyMode();
            if (st.sub === "trip") $("stopFrom").focus();
        }),
    );
    $("swapB").addEventListener("click", () => {
        const from = $("from"),
            to = $("to");
        [from.value, to.value] = [to.value, from.value];
        [from.dataset.code, to.dataset.code] = [
            to.dataset.code || "",
            from.dataset.code || "",
        ];
    });
    $("swapS").addEventListener("click", () => {
        const from = $("stopFrom");
        const to = $("stopTo");
        if (!from.value || !to.value) return;
        const fromValue = from.value;
        from.value = to.value;
        refreshStopTo();
        if ([...to.options].some((o) => o.value === fromValue)) {
            to.value = fromValue;
        }
    });
    $("stopFrom").addEventListener("change", refreshStopTo);
    $("go").addEventListener("click", run);

    /* ---------- searches ---------- */
    const codeOf = (el) =>
        el.dataset.code || st.labels.get(el.value.trim()) || null;
    const bld = (code) => st.buildings.find((b) => b.code === code);
    const ll = (o) => [o.lat, o.lng];

    async function runBuilding() {
        const from = codeOf($("from")),
            to = codeOf($("to"));
        if (!from || !to)
            return msg("Pilih gedung asal dan tujuan dari daftar.");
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
        const rows = [];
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
            mode: d.mode,
            from: d.start,
            to: d.destination,
            min: d.time_min,
            sub: fmtDist(d.dist_m),
            rows,
            note: d.recommend_walking
                ? "Rute kendaraan ini memutar. Untuk jarak ini, jalan kaki lebih cepat."
                : hasLegs
                  ? "Garis putus-putus adalah jalan kaki dari/ke gedung; garis penuh adalah rute kendaraan."
                  : null,
        });
        revealResult();
    }

    /* ---------- Bikun: jalan + Bikun & halte ke halte ---------- */
    const distLabel = (m) =>
        m === undefined || m === null || m <= 0 ? "" : ` · ${fmtDist(m)}`;

    const stopItems = (names) =>
        names
            .map((name, i) => {
                const edge = i === 0 || i === names.length - 1;
                return `<li class="flex gap-2 ${edge ? "font-semibold text-forest" : ""}"><span class="w-5 shrink-0 text-right text-gray-400">${i + 1}.</span><span>${esc(name)}</span></li>`;
            })
            .join("");

    async function runMulti() {
        st.hasSearched = true;
        const from = codeOf($("from")),
            to = codeOf($("to"));
        if (!from || !to)
            return msg("Pilih gedung asal dan tujuan dari daftar.");
        if (from === to)
            return msg("Asal dan tujuan sama. Pilih gedung yang berbeda.");

        let d;
        try {
            d = await Api.multimodal(from, to);
        } catch (e) {
            if (e.status === 404) return bikunUnavailable(from, to);
            throw e;
        }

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

        // Detail perjalanan Bikun dari endpoint bikun-trip.
        let trip = null;
        if (s1 && s2) {
            try {
                trip = await Api.bikunTrip(s1.id, s2.id, false);
            } catch {
                /* tetap tampilkan hasil multimodal */
            }
        }

        // 1. Jalan kaki: gedung asal -> halte naik
        if (d.start_walk_geometry?.length > 1) {
            MapView.line(d.start_walk_geometry, ORANGE, "2 8");
        }

        // 2. Bikun: halte naik -> halte turun, warna sesuai jalur.
        const bikunColor = LINE_COLORS[d.line] || GREEN;
        if (d.bikun_geometry?.length > 1) {
            MapView.line(d.bikun_geometry, bikunColor);
        }

        // 3. Jalan kaki: halte turun -> gedung tujuan
        if (d.end_walk_geometry?.length > 1) {
            MapView.line(d.end_walk_geometry, ORANGE, "2 8");
        }
        if (trip) {
            trip.stops
                .slice(1, -1)
                .map((s) => st.stops.find((x) => x.id === s.id))
                .filter(Boolean)
                .forEach((s) =>
                    MapView.pin(ll(s), "", bikunColor, s.name, true),
                );
        }
        MapView.pin(ll(bld(from)), "A", GREEN, d.start);
        if (s1) MapView.pin(ll(s1), "", bikunColor, `Naik: ${s1.name}`, true);
        if (s2)
            MapView.pin(ll(s2), "", bikunColor, `Turun: ${s2.name}`, true);
        MapView.pin(ll(bld(to)), "B", ORANGE, d.destination);
        MapView.fit();

        const e = d.estimate || {};
        const walk1 = e.start_walk_minutes || 0;
        const walk2 = e.end_walk_minutes || 0;
        const wait =
            e.bikun_waiting_minutes ?? (trip ? trip.estimate.waiting_minutes : 5);
        const ride =
            e.bikun_travel_minutes ??
            (trip
                ? trip.estimate.travel_minutes
                : Math.max(0, (e.bikun_minutes || 0) - wait));
        const total = e.total_minutes || 0;
        const dist = e.bikun_distance_m ?? (trip ? trip.estimate.distance_m : null);
        const stopNames = trip ? trip.stops.map((s) => s.name) : [];
        const fasterWalk =
            d.walking_minutes && d.walking_minutes + 1 < total;
        const walkNote = fasterWalk
            ? ` Jalan kaki langsung sekitar ${fmtMin(d.walking_minutes)} menit, lebih cepat dari Bikun.`
            : "";

        view(`<div class="rounded-xl border border-forest/20 bg-mist p-4">
      <div class="flex items-start justify-between gap-2">
        <div class="min-w-0">
          <p class="text-sm font-semibold">Jalan kaki + Bikun</p>
          <p class="truncate text-xs text-gray-500">${esc(d.start)} → ${esc(d.destination)}</p>
        </div>
        ${lineBadge(d.line)}
      </div>
      <div class="mt-3 flex items-end gap-2">
        <span class="text-5xl font-semibold leading-none">${fmtMin(total)}</span>
        <span class="pb-1 text-sm text-gray-600">menit total</span>
        ${dist ? `<span class="ml-auto border-l border-forest/20 pl-3 text-sm font-medium">${fmtDist(dist)}</span>` : ""}
      </div>
      <div class="mt-3 grid grid-cols-4 gap-1 text-center text-xs text-gray-600">
        <div class="rounded-lg bg-white px-1 py-2"><span class="block text-sm font-semibold text-forest">${fmtMin(walk1)} mnt</span>jalan</div>
        <div class="rounded-lg bg-white px-1 py-2"><span class="block text-sm font-semibold text-forest">${fmtMin(wait)} mnt</span>tunggu</div>
        <div class="rounded-lg bg-white px-1 py-2"><span class="block text-sm font-semibold text-forest">${fmtMin(ride)} mnt</span>Bikun</div>
        <div class="rounded-lg bg-white px-1 py-2"><span class="block text-sm font-semibold text-forest">${fmtMin(walk2)} mnt</span>jalan</div>
      </div>
      <ol class="mt-4 space-y-3">
        <li class="flex gap-3">
          <span class="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-orange-100 text-xs font-bold text-orange-700">1</span>
          <div class="min-w-0 flex-1">
            <p class="text-sm font-semibold">Jalan kaki ke halte ${esc(d.start_stop)}</p>
            <p class="text-xs text-gray-500">${fmtMin(walk1)} menit${distLabel(e.start_walk_distance_m)}</p>
          </div>
        </li>
        <li class="flex gap-3">
          <span class="grid h-6 w-6 shrink-0 place-items-center rounded-full text-xs font-bold text-white" style="background:${LINE_COLORS[d.line] || "#374151"}">2</span>
          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-center gap-2">
              <p class="text-sm font-semibold">Naik Bikun</p>
              ${trip ? `<span class="text-xs text-gray-500">${trip.stops.length} halte</span>` : ""}
            </div>
            <dl class="mt-1 space-y-0.5 text-sm">
              <div class="flex justify-between gap-2"><dt class="text-gray-500">Naik di</dt><dd class="text-right font-medium">${esc(d.start_stop)}</dd></div>
              <div class="flex justify-between gap-2"><dt class="text-gray-500">Turun di</dt><dd class="text-right font-medium">${esc(d.end_stop)}</dd></div>
              <div class="flex justify-between gap-2"><dt class="text-gray-500">Di bus</dt><dd class="text-right font-medium">${fmtMin(ride)} menit</dd></div>
              <div class="flex justify-between gap-2"><dt class="text-gray-500">Menunggu</dt><dd class="text-right font-medium">${fmtMin(wait)} menit</dd></div>
            </dl>
            ${
                stopNames.length > 2
                    ? `<details class="mt-2 rounded-lg bg-white px-3 py-2"><summary class="cursor-pointer text-xs font-medium text-gray-600">Lihat ${stopNames.length} halte yang dilewati</summary><ol class="mt-2 space-y-0.5 text-xs text-gray-600">${stopItems(stopNames)}</ol></details>`
                    : ""
            }
          </div>
        </li>
        <li class="flex gap-3">
          <span class="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-orange-100 text-xs font-bold text-orange-700">3</span>
          <div class="min-w-0 flex-1">
            <p class="text-sm font-semibold">Jalan kaki ke ${esc(d.destination)}</p>
            <p class="text-xs text-gray-500">${fmtMin(walk2)} menit${distLabel(e.end_walk_distance_m)}</p>
          </div>
        </li>
      </ol>
      ${fasterWalk ? `<button id="useWalking" class="mt-3 w-full rounded-lg border border-forest/20 bg-white px-3 py-2 text-sm font-semibold text-forest hover:bg-gray-50">Jalan kaki lebih cepat (${fmtMin(d.walking_minutes)} menit)</button>` : ""}
      <p class="mt-3 text-xs text-gray-500">Garis oranye = jalan kaki, garis berwarna = jalur Bikun.${esc(walkNote)}</p>
    </div>`);

        $("useWalking")?.addEventListener("click", () => {
            st.mode = "walking";
            applyMode();
            run();
        });
        revealResult();
    }

    async function bikunUnavailable(from, to) {
        let walk = null;
        try {
            walk = await Api.buildingRoute(from, to, "walking");
        } catch {
            /* tetap tampilkan pesan */
        }

        if (walk?.geometry?.length > 1) {
            MapView.clear();
            MapView.line(walk.geometry, ORANGE);
            MapView.pin(ll(bld(from)), "A", GREEN, walk.start);
            MapView.pin(ll(bld(to)), "B", ORANGE, walk.destination);
            MapView.fit();
        }

        const mins = walk ? fmtMin(walk.time_min) : null;
        const dist = walk ? fmtDist(walk.dist_m) : null;
        view(`<div class="rounded-xl border border-forest/20 bg-white p-4">
      <p class="text-sm font-semibold">Bikun tidak lebih cepat untuk rute ini</p>
      <p class="mt-2 text-sm text-gray-600">${
          mins
              ? `Rute ini lebih efisien ditempuh jalan kaki: <b>${mins} menit</b> (${dist}).`
              : "Tidak ada kombinasi Bikun yang efisien untuk pasangan gedung ini."
      }</p>
      ${
          mins
              ? `<button id="useWalking" class="mt-3 w-full rounded-lg bg-forest px-3 py-2 text-sm font-semibold text-white hover:bg-gray-800">Tampilkan rute jalan kaki</button>`
              : ""
      }
      <p class="mt-3 text-xs text-gray-500">Coba pilih gedung lain, atau gunakan tab Jalan kaki.</p>
    </div>`);

        $("useWalking")?.addEventListener("click", () => {
            st.mode = "walking";
            applyMode();
            run();
        });
        revealResult();
    }

    async function runTrip() {
        st.hasSearched = true;
        const s1 = stopById($("stopFrom").value);
        const s2 = stopById($("stopTo").value);

        if (!s1 || !s2) return msg("Pilih halte asal dan tujuan.");
        if (s1.id === s2.id)
            return msg("Halte asal dan tujuan sama. Pilih halte yang berbeda.");
        if (s1.line !== s2.line)
            return msg("Pilih halte pada jalur yang sama (Biru atau Merah).");

        const trip = await Api.bikunTrip(s1.id, s2.id);
        const geometry =
            trip.geometry?.length > 1
                ? trip.geometry
                : [
                      [s1.lat, s1.lng],
                      [s2.lat, s2.lng],
                  ];

        const lineColor = LINE_COLORS[trip.line] || GREEN;
        MapView.clear();
        MapView.line(geometry, lineColor);
        MapView.pin([s1.lat, s1.lng], "A", lineColor, `Naik: ${s1.name}`);
        MapView.pin([s2.lat, s2.lng], "B", lineColor, `Turun: ${s2.name}`);
        trip.stops
            .slice(1, -1)
            .map((s) => stopById(s.id))
            .filter(Boolean)
            .forEach((s) =>
                MapView.pin([s.lat, s.lng], "", lineColor, s.name, true),
            );
        MapView.fit();

        const e = trip.estimate;
        view(`<div class="rounded-xl border border-forest/20 bg-mist p-4">
      <div class="flex items-start justify-between gap-2">
        <div class="min-w-0">
          <p class="text-sm font-semibold">Bikun halte ke halte</p>
          <p class="truncate text-xs text-gray-500">${esc(s1.name)} → ${esc(s2.name)}</p>
        </div>
        ${lineBadge(trip.line)}
      </div>
      <div class="mt-3 flex items-end gap-2">
        <span class="text-5xl font-semibold leading-none">${fmtMin(e.total_minutes)}</span>
        <span class="pb-1 text-sm text-gray-600">menit total</span>
        <span class="ml-auto border-l border-forest/20 pl-3 text-sm font-medium">${fmtDist(e.distance_m)}</span>
      </div>
      <div class="mt-3 grid grid-cols-2 gap-1 text-center text-xs text-gray-600">
        <div class="rounded-lg bg-white px-1 py-2"><span class="block text-base font-semibold text-forest">${fmtMin(e.travel_minutes)} mnt</span>di bus</div>
        <div class="rounded-lg bg-white px-1 py-2"><span class="block text-base font-semibold text-forest">${fmtMin(e.waiting_minutes)} mnt</span>menunggu</div>
      </div>
      <dl class="mt-3 space-y-1 text-sm">
        <div class="flex justify-between gap-2"><dt class="text-gray-500">Naik di</dt><dd class="text-right font-medium">${esc(s1.name)}</dd></div>
        <div class="flex justify-between gap-2"><dt class="text-gray-500">Turun di</dt><dd class="text-right font-medium">${esc(s2.name)}</dd></div>
        <div class="flex justify-between gap-2"><dt class="text-gray-500">Jumlah halte</dt><dd class="text-right font-medium">${trip.stops.length} halte</dd></div>
      </dl>
      <details class="mt-3 rounded-lg bg-white px-3 py-2">
        <summary class="cursor-pointer text-xs font-semibold text-gray-700">Lihat urutan ${trip.stops.length} halte</summary>
        <ol class="mt-2 space-y-0.5 text-xs text-gray-600">${stopItems(trip.stops.map((s) => s.name))}</ol>
      </details>
      <p class="mt-3 text-xs text-gray-500">Bikun berjalan satu arah, jadi rute bisa memutar melewati halte lain. Estimasi memakai kecepatan 20 km/jam dan waktu tunggu 5 menit.</p>
    </div>`);

        revealResult();
    }

    async function run() {
        st.hasSearched = true;
        MapView.clear();
        loading();
        $("go").disabled = true;
        try {
            if (st.mode === "bikun") {
                if (st.sub === "trip") await runTrip();
                else await runMulti();
            } else {
                await runBuilding();
            }
        } catch (e) {
            msg(e.message, e.status === 404 ? "text-gray-600" : "text-red-700");
        } finally {
            $("go").disabled = false;
        }
    }

    /* ---------- init ---------- */
    applyMode();
    createCombobox($("from"), $("fromList"), $("to"));
    createCombobox($("to"), $("toList"));
    Api.buildings()
        .then(fillBuildings)
        .catch((e) =>
            msg("Gagal memuat daftar gedung: " + e.message, "text-red-700"),
        );
    Api.bikunStops()
        .then((d) => fillStops(d.stops))
        .catch(() => {});
})();

"use client";

import { useMemo, useState } from "react";
import {
  AlertLevel,
  SAMPLE_SIGNALS,
  assessAllSignals,
} from "@/lib/telemetry";

export default function HomePage() {
  const [levelFilter, setLevelFilter] = useState<AlertLevel | "ALL">("ALL");
  const [only3T, setOnly3T] = useState(false);
  const [search, setSearch] = useState("");

  const allAssessments = useMemo(() => assessAllSignals(SAMPLE_SIGNALS), []);

  const filtered = useMemo(() => {
    const query = search.trim().toLowerCase();
    return allAssessments.filter((item) => {
      if (levelFilter !== "ALL" && item.overall_level !== levelFilter) {
        return false;
      }
      if (only3T && !item.signal.is_3t) {
        return false;
      }
      if (query) {
        const haystack =
          `${item.signal.station_name} ${item.signal.province} ${item.signal.district} ${item.signal.island}`.toLowerCase();
        if (!haystack.includes(query)) return false;
      }
      return true;
    });
  }, [allAssessments, levelFilter, only3T, search]);

  const counts = useMemo(() => {
    const summary: Record<AlertLevel, number> = {
      Awas: 0,
      Siaga: 0,
      Waspada: 0,
      Normal: 0,
    };
    for (const item of allAssessments) {
      summary[item.overall_level] += 1;
    }
    return summary;
  }, [allAssessments]);

  const active3T = useMemo(
    () =>
      allAssessments.filter(
        (a) => a.signal.is_3t && a.overall_level !== "Normal"
      ).length,
    [allAssessments]
  );

  return (
    <main className="container">
      <header className="header">
        <div>
          <h1>Disaster-Resilience &amp; Regional Startup Telemetry Hub</h1>
          <p className="subtitle">
            Agregasi sinyal dini multi-bahaya (curah hujan, tinggi muka air,
            gempa, angin, ISPU) untuk mendukung ekosistem startup ketangguhan
            bencana Kemenekraf dan pemerataan wilayah GSIH / 3T.
          </p>
        </div>
        <div className="pill-row">
          <span className="pill">Kemenekraf Resilience</span>
          <span className="pill">GSIH Regional Hub</span>
          <span className="pill">3T Priority Mesh</span>
        </div>
      </header>

      <section className="summary-grid" aria-label="Ringkasan Status Peringatan">
        <div className="stat-card">
          <div className="stat-label">Status Awas</div>
          <div className="stat-value" style={{ color: "#f87171" }}>
            {counts.Awas}
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Status Siaga</div>
          <div className="stat-value" style={{ color: "#fb923c" }}>
            {counts.Siaga}
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Status Waspada</div>
          <div className="stat-value" style={{ color: "#facc15" }}>
            {counts.Waspada}
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Zona 3T Terdampak</div>
          <div className="stat-value" style={{ color: "#38bdf8" }}>
            {active3T}
          </div>
        </div>
      </section>

      <section className="controls" aria-label="Filter Telemetri">
        <input
          type="text"
          placeholder="Cari provinsi, kabupaten, atau stasiun..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select
          aria-label="Filter level peringatan"
          value={levelFilter}
          onChange={(e) => setLevelFilter(e.target.value as AlertLevel | "ALL")}
        >
          <option value="ALL">Semua Level</option>
          <option value="Awas">Awas</option>
          <option value="Siaga">Siaga</option>
          <option value="Waspada">Waspada</option>
          <option value="Normal">Normal</option>
        </select>
        <label>
          <input
            type="checkbox"
            checked={only3T}
            onChange={(e) => setOnly3T(e.target.checked)}
          />
          Hanya Wilayah 3T
        </label>
      </section>

      <section className="cards-grid" aria-label="Daftar Stasiun Telemetri">
        {filtered.map((item) => (
          <article key={item.signal.signal_id} className="station-card">
            <div className="station-top">
              <div>
                <div className="station-name">{item.signal.station_name}</div>
                <div className="station-loc">
                  {item.signal.district}, {item.signal.province} (
                  {item.signal.island})
                </div>
              </div>
              <span className={`badge badge-${item.overall_level}`}>
                {item.overall_level} · {item.composite_score}
              </span>
            </div>

            <div className="pill-row">
              {item.signal.is_3t && <span className="pill">Wilayah 3T</span>}
              {item.signal.gsih_hub && <span className="pill">GSIH Hub</span>}
              {item.compound_escalation && (
                <span className="pill">Eskalasi Multi-Bahaya</span>
              )}
            </div>

            <div className="metrics-grid">
              {item.findings.map((finding) => (
                <div key={finding.hazard} className="metric-box">
                  <div className="metric-box-label">{finding.metric_label}</div>
                  <div className="metric-box-val">
                    {finding.value} {finding.unit}
                  </div>
                </div>
              ))}
            </div>

            <p className="notes">{item.signal.notes}</p>

            <div className="startup-section">
              <div className="startup-title">
                Startup Ketangguhan Siaga ({item.matched_startups.length})
              </div>
              {item.matched_startups.length === 0 ? (
                <p className="station-loc">
                  Pemantauan rutin — tidak diperlukan aktivasi darurat.
                </p>
              ) : (
                item.matched_startups.map((startup) => (
                  <div key={startup.startup_id} className="startup-item">
                    <strong>{startup.name}</strong> ({startup.province}) · SLA{" "}
                    {startup.readiness_minutes}m
                    <div className="station-loc">
                      {startup.capabilities.slice(0, 2).join(" • ")}
                    </div>
                  </div>
                ))
              )}
            </div>
          </article>
        ))}
      </section>
    </main>
  );
}

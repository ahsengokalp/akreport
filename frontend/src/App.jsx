import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import "./App.css";
import logo from "./assets/logo.png";

import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement,
} from "chart.js";
import { Doughnut, Bar } from "react-chartjs-2";

const centerTextPlugin = {
  id: "centerTextPlugin",
  afterDraw(chart, args, pluginOptions) {
    const { ctx, chartArea } = chart;
    if (!chartArea) return;

    const value = pluginOptions?.value ?? "";
    const title = pluginOptions?.title ?? "";

    const x = (chartArea.left + chartArea.right) / 2;
    const y = (chartArea.top + chartArea.bottom) / 2;

    ctx.save();
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";

    // Title
    ctx.fillStyle = "rgba(234,240,255,.65)";
    ctx.font =
      "600 12px ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial";
    ctx.fillText(title, x, y - 10);

    // Value
    ctx.fillStyle = "rgba(234,240,255,.95)";
    ctx.font =
      "900 28px ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial";
    ctx.fillText(String(value), x, y + 14);

    ctx.restore();
  },
};

ChartJS.register(
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement,
  centerTextPlugin,
);

const API_BASE = "http://127.0.0.1:8000/api/v1";

export default function App() {
  const [hotels, setHotels] = useState([]);
  const [selectedHotelId, setSelectedHotelId] = useState("");
  const [insights, setInsights] = useState(null);
  const [loadingHotels, setLoadingHotels] = useState(true);
  const [loadingInsights, setLoadingInsights] = useState(false);
  const [error, setError] = useState("");

  const selectedHotel = useMemo(
    () => hotels.find((h) => String(h.id) === String(selectedHotelId)),
    [hotels, selectedHotelId],
  );

  async function fetchHotels() {
    setLoadingHotels(true);
    setError("");
    try {
      const res = await fetch(`${API_BASE}/hotels`);
      if (!res.ok) throw new Error(`Hotels request failed: ${res.status}`);
      const data = await res.json();
      setHotels(data);
      if (data?.length && !selectedHotelId)
        setSelectedHotelId(String(data[0].id));
    } catch (e) {
      setError(e.message || "Unknown error");
    } finally {
      setLoadingHotels(false);
    }
  }

  async function fetchInsights(hotelId) {
    if (!hotelId) return;
    setLoadingInsights(true);
    setError("");
    try {
      const res = await fetch(`${API_BASE}/hotels/${hotelId}/insights`);
      if (!res.ok) throw new Error(`Insights request failed: ${res.status}`);
      const data = await res.json();
      setInsights(data);
    } catch (e) {
      setError(e.message || "Unknown error");
    } finally {
      setLoadingInsights(false);
    }
  }

  async function syncReviews() {
    if (!selectedHotelId) return;
    setLoadingInsights(true);
    setError("");
    try {
      const res = await fetch(
        `${API_BASE}/hotels/${selectedHotelId}/sync-reviews`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ count: 30 }),
        },
      );
      if (!res.ok) throw new Error(`Sync failed: ${res.status}`);
      // Sync sonrası otomatik insights çek
      await fetchInsights(selectedHotelId);
    } catch (e) {
      setError(e.message || "Unknown error");
    } finally {
      setLoadingInsights(false);
    }
  }

  async function runAnalyze() {
    if (!selectedHotelId) return;
    setLoadingInsights(true);
    setError("");
    try {
      const res = await fetch(`${API_BASE}/hotels/${selectedHotelId}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      });
      if (!res.ok) throw new Error(`Analyze failed: ${res.status}`);
      // Analyze sonrası otomatik insights çek
      await fetchInsights(selectedHotelId);
    } catch (e) {
      setError(e.message || "Unknown error");
    } finally {
      setLoadingInsights(false);
    }
  }

  useEffect(() => {
    fetchHotels();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (selectedHotelId) fetchInsights(selectedHotelId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedHotelId]);

  const totals = insights?.totals || { reviews: 0, pos: 0, neg: 0, neu: 0 };

  const sentimentChart = useMemo(() => {
    return {
      labels: ["Pozitif", "Negatif", "Nötr"],
      datasets: [{ data: [totals.pos || 0, totals.neg || 0, totals.neu || 0] }],
    };
  }, [totals.pos, totals.neg, totals.neu]);

  const categoryChart = useMemo(() => {
    const dist = insights?.category_distribution || {};
    const entries = Object.entries(dist)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 8);
    return {
      labels: entries.map(([k]) => k),
      datasets: [{ label: "Yorum Sayısı", data: entries.map(([, v]) => v) }],
    };
  }, [insights]);

  const pdfUrl = selectedHotelId
    ? `${API_BASE}/hotels/${selectedHotelId}/report.pdf`
    : "#";

  return (
    <div className="shell">
      <div className="container glow">
        <div className="topbar">
          <div>
            <div className="brandRow">
              <motion.img
                className="logo"
                src={logo}
                alt="AkReport"
                animate={{ y: [0, -6, 0] }}
                transition={{ duration: 2.6, repeat: Infinity, ease: "easeInOut" }}
              />

              <div>
                <div className="title">AkReport</div>
                <div className="subtitle">Otel yorumlarından otomatik içgörü ve rapor</div>

                <div className="badges">
                  <span className="badgeAI">⚡ AI Powered Analytics</span>
                  <span className="badgeLive">
                    <span className="liveDot" />
                    Live
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="controls">
            <div>
              <label className="label">Otel</label>
              <select
                className="select"
                value={selectedHotelId}
                onChange={(e) => setSelectedHotelId(e.target.value)}
                disabled={loadingHotels || hotels.length === 0}
              >
                {loadingHotels ? (
                  <option>Yükleniyor...</option>
                ) : hotels.length === 0 ? (
                  <option>Otel bulunamadı</option>
                ) : (
                  hotels.map((h) => (
                    <option key={h.id} value={h.id}>
                      #{h.id} — {h.name}
                    </option>
                  ))
                )}
              </select>
            </div>

            <button className="btn" onClick={syncReviews} style={{ cursor: "pointer" }}>
              <span>{loadingInsights ? "..." : "Yorumları Çek"}</span>
            </button>

            <button className="btn" onClick={runAnalyze} style={{ cursor: "pointer" }}>
              <span>{loadingInsights ? "..." : "Analizi Güncelle"}</span>
            </button>

            <a className="btn" href={pdfUrl} target="_blank" rel="noreferrer">
              <span>PDF İndir</span>
              <span style={{ opacity: 0.7 }}>↗</span>
            </a>
          </div>
        </div>

        {error && (
          <div
            className="card"
            style={{
              padding: 12,
              borderColor: "rgba(255,80,80,.35)",
              background: "rgba(255,80,80,.10)",
            }}
          >
            <b>Hata:</b> {error}
          </div>
        )}

        <div className="gridKpi">
          <Kpi
            title="Toplam Yorum"
            value={loadingInsights ? "…" : totals.reviews}
          />
          <Kpi title="Pozitif" value={loadingInsights ? "…" : totals.pos} />
          <Kpi title="Negatif" value={loadingInsights ? "…" : totals.neg} />
          <Kpi title="Nötr" value={loadingInsights ? "…" : totals.neu} />
          <Kpi title="Seçili Otel" value={selectedHotel?.name || "-"} small />
        </div>

        <div className="mainGrid">
          <div className="leftGrid">
            <motion.div
              className="card cardHover"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.35 }}
            >
              <div className="cardHead">Sentiment Dağılımı</div>
              <div
                className="cardBody"
                style={{ height: 320, display: "grid", placeItems: "center" }}
              >
                {loadingInsights ? (
                  <div className="hint">Yükleniyor…</div>
                ) : (
                  <div style={{ width: 300, height: 300 }}>
                    <Doughnut
                      data={sentimentChart}
                      options={{
                        plugins: {
                          legend: {
                            position: "bottom",
                            labels: { color: "#EAF0FF" },
                          },
                          centerTextPlugin: {
                            title: "Toplam Yorum",
                            value: totals.reviews || 0,
                          },
                        },
                        cutout: "70%",
                      }}
                    />
                  </div>
                )}
              </div>
            </motion.div>

            <motion.div
              className="card cardHover"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.35, delay: 0.04 }}
            >
              <div className="cardHead">Kategori Dağılımı (Top 8)</div>
              <div className="cardBody" style={{ height: 320 }}>
                {loadingInsights ? (
                  <div className="hint">Yükleniyor…</div>
                ) : (
                  <Bar
                    data={categoryChart}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: { legend: { display: false } },
                      scales: {
                        x: {
                          ticks: { color: "rgba(234,240,255,.70)" },
                          grid: { color: "rgba(255,255,255,.06)" },
                        },
                        y: {
                          beginAtZero: true,
                          ticks: { color: "rgba(234,240,255,.70)" },
                          grid: { color: "rgba(255,255,255,.06)" },
                        },
                      },
                    }}
                  />
                )}
              </div>
            </motion.div>
          </div>

          <div style={{ display: "grid", gap: 12 }}>
            <motion.div
              className="card cardHover"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.35, delay: 0.08 }}
            >
              <div className="cardHead">En Çok Şikayet Edilenler (Top 5)</div>
              <div className="cardBody">
                <List
                  items={insights?.top_complaints}
                  type="neg"
                  loading={loadingInsights}
                />
              </div>
            </motion.div>

            <motion.div
              className="card cardHover"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.35, delay: 0.12 }}
            >
              <div className="cardHead">Güçlü Yönler (Top 5)</div>
              <div className="cardBody">
                <List
                  items={insights?.top_strengths}
                  type="pos"
                  loading={loadingInsights}
                />
              </div>
            </motion.div>

            <div className="pill">
              <span>Demo vibe ✓</span>
              <span style={{ opacity: 0.55 }}>•</span>
              <span>Glass UI</span>
              <span style={{ opacity: 0.55 }}>•</span>
              <span>PDF export</span>
            </div>
          </div>
        </div>

        <div style={{ marginTop: 14 }} className="hint">
          Seçili otel:{" "}
          <b style={{ color: "rgba(234,240,255,.9)" }}>
            {selectedHotel?.name || "-"}
          </b>
        </div>
      </div>
    </div>
  );
}

function Kpi({ title, value, small }) {
  return (
    <motion.div
      className="card kpi cardHover"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
    >
      <div className="kpiTitle">{title}</div>
      <div className="kpiValue" style={{ fontSize: small ? 16 : 28 }}>
        {value}
      </div>
    </motion.div>
  );
}

function List({ items, type, loading }) {
  if (loading) return <div className="hint">Yükleniyor…</div>;
  if (!items || items.length === 0) return <div className="hint">Veri yok</div>;

  return (
    <div style={{ display: "grid", gap: 10, marginTop: 8 }}>
      {items.map((it) => (
        <div key={it.category} className="listRow">
          <div style={{ fontWeight: 950 }}>{it.category}</div>
          <div className="badge">
            {type === "neg"
              ? `Negatif: ${it.neg_count} (${Math.round(it.neg_ratio * 100)}%)`
              : `Pozitif: ${it.pos_count} (${Math.round(it.pos_ratio * 100)}%)`}
          </div>
        </div>
      ))}
    </div>
  );
}

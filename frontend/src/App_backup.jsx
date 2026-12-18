
import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

const navigation = [
  { id: "dashboard", label: "Dashboard", icon: "⌂" },
  { id: "new-chart", label: "Create Kundali", icon: "✦" },
  { id: "saved-charts", label: "Saved Kundalis", icon: "▤" },
  { id: "divisional", label: "Divisional Charts", icon: "◈" },
  { id: "dasha", label: "Vimshottari Dasha", icon: "◷" },
];

const initialForm = {
  birth_date: "",
  birth_time: "",
  timezone: "+05:30",
  birth_place: "",
  latitude: "",
  longitude: "",
  ayanamsha_mode: "mean",
};

function App() {
  const [activePage, setActivePage] = useState("dashboard");

  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const pageTitle =
    navigation.find((item) => item.id === activePage)?.label ||
    "Dashboard";

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));

    setError("");
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setError("");
    setResult(null);

    if (
      !form.birth_date ||
      !form.birth_time ||
      !form.birth_place.trim() ||
      form.latitude === "" ||
      form.longitude === ""
    ) {
      setError("Please complete all birth details.");
      return;
    }

    if (!/^[+-](0\d|1[0-4]):[0-5]\d$/.test(form.timezone)) {
      setError("Enter a valid timezone offset, for example +05:30.");
      return;
    }

    const latitude = Number(form.latitude);
    const longitude = Number(form.longitude);

    if (
      !Number.isFinite(latitude) ||
      latitude < -90 ||
      latitude > 90
    ) {
      setError("Latitude must be between -90 and 90.");
      return;
    }

    if (
      !Number.isFinite(longitude) ||
      longitude < -180 ||
      longitude > 180
    ) {
      setError("Longitude must be between -180 and 180.");
      return;
    }

    const birthDateTime =
      `${form.birth_date}T${form.birth_time}${form.timezone}`;

    const requestBody = {
      birth_datetime: birthDateTime,
      latitude,
      longitude,
      birth_place: form.birth_place.trim(),
      ayanamsha_mode: form.ayanamsha_mode,
    };

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/birth-chart`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(requestBody),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to calculate the birth chart."
        );
      }

      setResult(data);
    } catch (err) {
      setError(
        err.message ||
          "Unable to connect to Astroveda API. Check that FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-symbol">ॐ</div>
          <div>
            <h1>Astroveda</h1>
            <span>VEDIC ASTROLOGY</span>
          </div>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-heading">WORKSPACE</p>

          <nav>
            {navigation.map((item) => (
              <button
                key={item.id}
                className={`nav-item ${
                  activePage === item.id ? "active" : ""
                }`}
                onClick={() => setActivePage(item.id)}
              >
                <span className="nav-icon">{item.icon}</span>
                {item.label}
              </button>
            ))}
          </nav>
        </div>

        <div className="sidebar-footer">
          <div className="footer-symbol">✧</div>
          <p>Astroveda</p>
          <span>Vedic Knowledge. Precise Calculations.</span>
          <small>Version 1.0.0</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="breadcrumb">ASTROVEDA / WORKSPACE</p>
            <h2>{pageTitle}</h2>
          </div>

          <div className="topbar-right">
            <span className="system-status">
              <span className="status-dot"></span>
              Vedic Engine
            </span>
            <div className="user-avatar">M</div>
          </div>
        </header>

        {/* DASHBOARD */}

        {activePage === "dashboard" && (
          <div className="page-content">
            <section className="welcome-section">
              <div>
                <p className="eyebrow">VEDIC ASTROLOGY PLATFORM</p>
                <h1>Welcome to Astroveda</h1>
                <p>
                  Explore birth charts, planetary positions, divisional
                  charts and Vimshottari Dasha.
                </p>
              </div>

              <div className="welcome-symbol">ॐ</div>
            </section>

            <section className="stats-grid">
              <div className="stat-card">
                <span className="stat-icon">✦</span>
                <p>Astrology System</p>
                <h3>Vedic</h3>
                <small>Sidereal Zodiac</small>
              </div>

              <div className="stat-card">
                <span className="stat-icon">☉</span>
                <p>Ayanamsha</p>
                <h3>Lahiri</h3>
                <small>Mean / True modes</small>
              </div>

              <div className="stat-card">
                <span className="stat-icon">◈</span>
                <p>Divisional Charts</p>
                <h3>16</h3>
                <small>Shodasha Vargas</small>
              </div>

              <div className="stat-card">
                <span className="stat-icon">◷</span>
                <p>Dasha System</p>
                <h3>Vimshottari</h3>
                <small>120-year cycle</small>
              </div>
            </section>

            <section className="section-block">
              <div className="section-heading">
                <div>
                  <h2>Astrology Workspace</h2>
                  <p>Access the main features of Astroveda.</p>
                </div>
              </div>

              <div className="feature-grid">
                <button
                  className="feature-card"
                  onClick={() => setActivePage("new-chart")}
                >
                  <span className="feature-icon">✧</span>
                  <h3>Create New Kundali</h3>
                  <p>
                    Enter birth details and calculate a Vedic birth chart.
                  </p>
                  <span className="feature-link">Create chart →</span>
                </button>

                <button
                  className="feature-card"
                  onClick={() => setActivePage("saved-charts")}
                >
                  <span className="feature-icon">▤</span>
                  <h3>Saved Kundalis</h3>
                  <p>
                    Access previously calculated and saved birth charts.
                  </p>
                  <span className="feature-link">View charts →</span>
                </button>

                <button
                  className="feature-card"
                  onClick={() => setActivePage("divisional")}
                >
                  <span className="feature-icon">◈</span>
                  <h3>Divisional Charts</h3>
                  <p>Explore D1 to D60 divisional chart calculations.</p>
                  <span className="feature-link">Explore Vargas →</span>
                </button>

                <button
                  className="feature-card"
                  onClick={() => setActivePage("dasha")}
                >
                  <span className="feature-icon">◷</span>
                  <h3>Vimshottari Dasha</h3>
                  <p>Explore Mahadasha and Antardasha periods.</p>
                  <span className="feature-link">View Dasha →</span>
                </button>
              </div>
            </section>

            <section className="information-panel">
              <div>
                <span className="information-icon">☼</span>
                <div>
                  <h3>Astroveda Calculation Engine</h3>
                  <p>
                    Powered by JPL DE440s ephemeris, ERFA astronomical
                    calculations and the Vedic Lahiri system.
                  </p>
                </div>
              </div>

              <span className="engine-label">
                API INTEGRATION
              </span>
            </section>

            <footer className="page-footer">
              Astroveda © 2026 · Vedic Astrology Platform
            </footer>
          </div>
        )}

        {/* CREATE KUNDALI */}

        {activePage === "new-chart" && (
          <div className="page-content">
            <section className="kundali-form-panel">
              <div className="form-heading">
                <span className="form-heading-icon">✧</span>
                <h2>Create New Kundali</h2>
                <p>
                  Enter accurate birth details to calculate your Vedic
                  birth chart.
                </p>
              </div>

              <form onSubmit={handleSubmit}>
                <div className="form-section">
                  <h3>Birth Details</h3>

                  <div className="form-grid">
                    <div className="form-field">
                      <label htmlFor="birth_date">
                        Date of Birth *
                      </label>
                      <input
                        id="birth_date"
                        type="date"
                        name="birth_date"
                        value={form.birth_date}
                        onChange={handleChange}
                        required
                      />
                    </div>

                    <div className="form-field">
                      <label htmlFor="birth_time">
                        Birth Time *
                      </label>
                      <input
                        id="birth_time"
                        type="time"
                        name="birth_time"
                        value={form.birth_time}
                        onChange={handleChange}
                        required
                      />
                    </div>

                    <div className="form-field">
                      <label htmlFor="timezone">
                        Timezone Offset *
                      </label>
                      <input
                        id="timezone"
                        type="text"
                        name="timezone"
                        value={form.timezone}
                        onChange={handleChange}
                        placeholder="+05:30"
                        required
                      />
                      <small>Example: India +05:30</small>
                    </div>

                    <div className="form-field">
                      <label htmlFor="birth_place">
                        Birth Place *
                      </label>
                      <input
                        id="birth_place"
                        type="text"
                        name="birth_place"
                        value={form.birth_place}
                        onChange={handleChange}
                        placeholder="City, State, Country"
                        required
                      />
                    </div>
                  </div>
                </div>

                <div className="form-section">
                  <h3>Geographical Coordinates</h3>

                  <div className="form-grid">
                    <div className="form-field">
                      <label htmlFor="latitude">
                        Latitude *
                      </label>
                      <input
                        id="latitude"
                        type="number"
                        name="latitude"
                        value={form.latitude}
                        onChange={handleChange}
                        placeholder="17.5511"
                        step="any"
                        min="-90"
                        max="90"
                        required
                      />
                    </div>

                    <div className="form-field">
                      <label htmlFor="longitude">
                        Longitude *
                      </label>
                      <input
                        id="longitude"
                        type="number"
                        name="longitude"
                        value={form.longitude}
                        onChange={handleChange}
                        placeholder="80.6178"
                        step="any"
                        min="-180"
                        max="180"
                        required
                      />
                    </div>
                  </div>
                </div>

                <div className="form-section">
                  <h3>Calculation Settings</h3>

                  <div className="form-grid">
                    <div className="form-field">
                      <label htmlFor="ayanamsha_mode">
                        Ayanamsha System
                      </label>

                      <select
                        id="ayanamsha_mode"
                        name="ayanamsha_mode"
                        value={form.ayanamsha_mode}
                        onChange={handleChange}
                      >
                        <option value="mean">
                          Mean Lahiri
                        </option>
                        <option value="true">
                          True Lahiri
                        </option>
                      </select>
                    </div>
                  </div>
                </div>

                {error && (
                  <div className="form-error" role="alert">
                    {error}
                  </div>
                )}

                <div className="form-actions">
                  <button
                    type="button"
                    className="secondary-button"
                    onClick={() => {
                      setForm(initialForm);
                      setError("");
                      setResult(null);
                    }}
                  >
                    Clear Form
                  </button>

                  <button
                    type="submit"
                    className="primary-button"
                    disabled={loading}
                  >
                    {loading
                      ? "Calculating Kundali..."
                      : "Calculate Kundali"}
                  </button>
                </div>
              </form>

              {result && (
                <section className="result-panel">
                  <div className="result-success">
                    <span>✓</span>
                    <div>
                      <h3>Kundali Generated Successfully</h3>
                      <p>
                        Your birth chart has been saved in Astroveda.
                      </p>
                    </div>
                  </div>

                  <div className="result-details">
                    <p>
                      <strong>Chart ID:</strong>
                      <span>{result.chart_id}</span>
                    </p>

                    <p>
                      <strong>Calculation Status:</strong>
                      <span>
                        {result.chart?.calculation_status || "Completed"}
                      </span>
                    </p>

                    <p>
                      <strong>Ascendant:</strong>
                      <span>
                        {result.chart?.ascendant?.rashi || "Available in chart data"}
                      </span>
                    </p>

                    <p>
                      <strong>Planets:</strong>
                      <span>
                        {result.chart?.planets?.length ?? 0}
                      </span>
                    </p>
                  </div>

                  <button
                    type="button"
                    className="secondary-button"
                    onClick={() => {
                      setActivePage("saved-charts");
                    }}
                  >
                    Continue to Saved Kundalis
                  </button>
                </section>
              )}
            </section>
          </div>
        )}

        {/* OTHER WORKSPACES */}

        {activePage !== "dashboard" &&
          activePage !== "new-chart" && (
            <div className="page-content">
              <section className="placeholder-panel">
                <span className="placeholder-icon">✧</span>
                <h2>{pageTitle}</h2>
                <p>
                  This workspace is being prepared. It will be
                  connected to the Astroveda calculation API.
                </p>

                <button
                  className="primary-button"
                  onClick={() => setActivePage("dashboard")}
                >
                  Back to Dashboard
                </button>
              </section>
            </div>
          )}
      </main>
    </div>
  );
}

export default App;


import { useEffect, useState } from "react";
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

const RASHIS = [
  "Mesha",
  "Vrishabha",
  "Mithuna",
  "Karka",
  "Simha",
  "Kanya",
  "Tula",
  "Vrischika",
  "Dhanu",
  "Makara",
  "Kumbha",
  "Meena",
];

const RASHI_TE = [
  "మేషం",
  "వృషభం",
  "మిథునం",
  "కర్కాటకం",
  "సింహం",
  "కన్య",
  "తుల",
  "వృశ్చికం",
  "ధనుస్సు",
  "మకరం",
  "కుంభం",
  "మీనం",
];

const NAKSHATRAS = [
  "Ashwini", "Bharani", "Krittika", "Rohini",
  "Mrigashira", "Ardra", "Punarvasu", "Pushya",
  "Ashlesha", "Magha", "Purva Phalguni",
  "Uttara Phalguni", "Hasta", "Chitra", "Swati",
  "Vishakha", "Anuradha", "Jyeshtha", "Mula",
  "Purva Ashadha", "Uttara Ashadha", "Shravana",
  "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
  "Uttara Bhadrapada", "Revati",
];

function getNakshatraDetails(longitude) {
  const value = Number(longitude);
  if (!Number.isFinite(value)) return null;

  const normalized = ((value % 360) + 360) % 360;
  const nakshatraSpan = 360 / 27;
  const padaSpan = nakshatraSpan / 4;
  const nakshatraIndex = Math.min(
    Math.floor(normalized / nakshatraSpan),
    26
  );
  const positionInNakshatra = normalized - nakshatraIndex * nakshatraSpan;

  return {
    nakshatra: NAKSHATRAS[nakshatraIndex],
    pada: Math.min(Math.floor(positionInNakshatra / padaSpan) + 1, 4),
  };
}

function prepareChartForDisplay(chart) {
  if (!chart) return chart;

  const planets = (chart.planets || []).map((planet) => {
    const longitude = planet.natal_sidereal_longitude ?? planet.sidereal_longitude;
    const details = getNakshatraDetails(longitude);

    return {
      ...planet,
      nakshatra: planet.nakshatra || details?.nakshatra || "",
      pada: planet.pada ?? details?.pada ?? null,
    };
  });

  const ascendantLongitude =
    chart.ascendant?.natal_sidereal_ascendant ??
    chart.ascendant?.sidereal_ascendant;
  const ascendantDetails = getNakshatraDetails(ascendantLongitude);

  return {
    ...chart,
    ascendant: {
      ...(chart.ascendant || {}),
      nakshatra: chart.ascendant?.nakshatra || ascendantDetails?.nakshatra || "",
      pada: chart.ascendant?.pada ?? ascendantDetails?.pada ?? null,
    },
    planets,
  };
}

const PLANET_TE = {
  Sun: "సూర్యుడు",
  Moon: "చంద్రుడు",
  Mars: "కుజుడు",
  Mercury: "బుధుడు",
  Jupiter: "గురువు",
  Venus: "శుక్రుడు",
  Saturn: "శని",
  Rahu: "రాహువు",
  Ketu: "కేతువు",
};

const NAKSHATRA_TE = {
  Ashwini: "అశ్విని",
  Bharani: "భరణి",
  Krittika: "కృత్తిక",
  Rohini: "రోహిణి",
  Mrigashira: "మృగశిర",
  Ardra: "ఆరుద్ర",
  Punarvasu: "పునర్వసు",
  Pushya: "పుష్యమి",
  Ashlesha: "ఆశ్లేష",
  Magha: "మఖ",
  "Purva Phalguni": "పుబ్బ",
  "Uttara Phalguni": "ఉత్తర",
  Hasta: "హస్త",
  Chitra: "చిత్త",
  Swati: "స్వాతి",
  Vishakha: "విశాఖ",
  Anuradha: "అనూరాధ",
  Jyeshtha: "జ్యేష్ఠ",
  Mula: "మూల",
  "Purva Ashadha": "పూర్వాషాఢ",
  "Uttara Ashadha": "ఉత్తరాషాఢ",
  Shravana: "శ్రవణం",
  Dhanishta: "ధనిష్ఠ",
  Shatabhisha: "శతభిషం",
  "Purva Bhadrapada": "పూర్వాభాద్ర",
  "Uttara Bhadrapada": "ఉత్తరాభాద్ర",
  Revati: "రేవతి",
};

function normalizeRashi(name) {
  if (!name) return "";

  const aliases = {
    Vrishabham: "Vrishabha",
    Mithunam: "Mithuna",
    Katakam: "Karka",
    Karkataka: "Karka",
    Simham: "Simha",
    Thulam: "Tula",
    Vrischikam: "Vrischika",
    Dhanusu: "Dhanu",
    Makaram: "Makara",
    Kumbham: "Kumbha",
    Meenam: "Meena",
  };

  return aliases[name] || name;
}

function translateRashi(name, language) {
  const normalized = normalizeRashi(name);

  if (language !== "te") return normalized;

  const index = RASHIS.indexOf(normalized);

  return index >= 0 ? RASHI_TE[index] : name;
}

function translatePlanet(name, language) {
  return language === "te"
    ? PLANET_TE[name] || name
    : name;
}

function translateNakshatra(name, language) {
  return language === "te"
    ? NAKSHATRA_TE[name] || name
    : name;
}

function ChartCell({
  house,
  planets,
  allPlanets = [],
  language,
  showHouse = true,
}) {
  if (!house) return null;

  const planetDetails = (planets || []).map((housePlanet) => {
    // Divisional house records store planets as strings (e.g. "Sun").
    // Also support object-shaped records for backward compatibility.
    const planetName =
      typeof housePlanet === "string"
        ? housePlanet
        : housePlanet?.planet || housePlanet?.name;

    const fullPlanet = allPlanets.find(
      (item) => (item.planet || item.name) === planetName
    );

    const rawDegree =
      fullPlanet?.degree_in_rashi ??
      (typeof housePlanet === "object"
        ? housePlanet?.degree_in_rashi ??
          housePlanet?.degree ??
          (housePlanet?.longitude !== null &&
          housePlanet?.longitude !== undefined &&
          Number.isFinite(Number(housePlanet.longitude))
            ? Number(housePlanet.longitude) % 30
            : null)
        : null);

    const hasDegree =
      rawDegree !== null &&
      rawDegree !== undefined &&
      rawDegree !== "" &&
      Number.isFinite(Number(rawDegree));

    return {
      name: planetName || "",
      degree: hasDegree ? Number(rawDegree).toFixed(2) : null,
      nakshatra: fullPlanet?.nakshatra ||
        (typeof housePlanet === "object" ? housePlanet?.nakshatra : "") || "",
      pada: fullPlanet?.pada ??
        (typeof housePlanet === "object" ? housePlanet?.pada : null) ?? null,
    };
  });

  return (
    <div className="kundali-cell">
      <div className="rashi-box-header">
        {showHouse && (
          <span className="chart-house-number">
            {language === "te"
              ? `భావం ${house.house_number}`
              : `House ${house.house_number}`}
          </span>
        )}

        <strong className="chart-rashi">
          {translateRashi(house.rashi, language)}
        </strong>

        <span className="chart-lord">
          {language === "te" ? "రాశి అధిపతి" : "Rashi Lord"}:{" "}
          {translatePlanet(house.lord, language)}
        </span>
      </div>

      <div className="rashi-box-content">
        {planetDetails.length > 0 ? (
          planetDetails.map((planet, index) => (
            <div className="placed-planet" key={`${planet.name}-${index}`}>
              <strong className="placed-planet-name">
                {translatePlanet(planet.name, language)}
              </strong>
              <span className="placed-planet-detail">
                {planet.degree !== null ? `${planet.degree}°` : ""}
                {planet.nakshatra
                  ? ` · ${translateNakshatra(planet.nakshatra, language)}`
                  : ""}
                {planet.pada
                  ? ` · ${language === "te" ? "పాదం" : "Pada"} ${planet.pada}`
                  : ""}
              </span>
            </div>
          ))
        ) : (
          <span className="empty-planet">—</span>
        )}
      </div>
    </div>
  );
}

/* =========================================
   NORTH INDIAN CHART
========================================= */

function NorthIndianChart({ chart, language }) {
  const houses = chart?.houses || [];

  // North Indian charts use fixed house positions (not fixed Rashi positions).
  // Each entry gives the visual centre of one of the 12 houses.
  const housePositions = {
    1:  { left: "50%", top: "16%" },
    2:  { left: "75%", top: "13%" },
    3:  { left: "87%", top: "36%" },
    4:  { left: "84%", top: "50%" },
    5:  { left: "87%", top: "64%" },
    6:  { left: "75%", top: "87%" },
    7:  { left: "50%", top: "84%" },
    8:  { left: "25%", top: "87%" },
    9:  { left: "13%", top: "64%" },
    10: { left: "16%", top: "50%" },
    11: { left: "13%", top: "36%" },
    12: { left: "25%", top: "13%" },
  };

  return (
    <div
      className="north-chart"
      style={{
        position: "relative",
        display: "block",
        width: "100%",
        aspectRatio: "1 / 1",
        minHeight: 0,
        background: "#fffaf0",
        border: "2px solid #a87536",
        boxSizing: "border-box",
        overflow: "hidden",
      }}
    >
      {/* Traditional North Indian diamond geometry */}
      <svg
        viewBox="0 0 100 100"
        preserveAspectRatio="none"
        aria-hidden="true"
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          pointerEvents: "none",
          zIndex: 1,
        }}
      >
        <g
          fill="none"
          stroke="#b98b4b"
          strokeWidth="0.38"
          vectorEffect="non-scaling-stroke"
        >
          <path d="M0 0 L100 100 M100 0 L0 100" />
          <path d="M50 0 L100 50 L50 100 L0 50 Z" />
        </g>
      </svg>

      {houses.map((house) => {
        const houseNumber = Number(house.house_number);
        const position = housePositions[houseNumber];
        if (!position) return null;

        return (
          <div
            className="north-chart-house"
            key={houseNumber}
            style={{
              position: "absolute",
              left: position.left,
              top: position.top,
              transform: "translate(-50%, -50%)",
              width: "27%",
              maxHeight: "31%",
              overflow: "hidden",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              textAlign: "center",
              padding: "2px",
              boxSizing: "border-box",
              zIndex: 2,
            }}
          >
            <ChartCell
              house={house}
              planets={house.planets || []}
              allPlanets={chart.planets || []}
              language={language}
              showHouse={true}
            />
          </div>
        );
      })}

      <div
        className="north-chart-center"
        style={{
          position: "absolute",
          left: "50%",
          top: "50%",
          transform: "translate(-50%, -50%)",
          width: "22%",
          height: "22%",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          textAlign: "center",
          background: "#fffaf0",
          color: "#654225",
          fontWeight: 700,
          fontSize: "clamp(9px, 1.5vw, 13px)",
          zIndex: 3,
          pointerEvents: "none",
        }}
      >
        {language === "te" ? (chart.chart_type || "జన్మ కుండలి") : (chart.chart_type || "D1 RASHI")}
      </div>
    </div>
  );
}

/* =========================================
   SOUTH INDIAN CHART
   FIXED RASHI POSITIONS
========================================= */

function SouthIndianChart({ chart, language }) {
  const houses = chart?.houses || [];

  // Traditional South Indian fixed Rashi positions.
  // Meena is always top-left.
  // Mesha follows immediately to its right.

  const positions = {
    Meena: [0, 0],
    Mesha: [0, 1],
    Vrishabha: [0, 2],
    Mithuna: [0, 3],

    Kumbha: [1, 0],
    Karka: [1, 3],

    Makara: [2, 0],
    Simha: [2, 3],

    Dhanu: [3, 0],
    Vrischika: [3, 1],
    Tula: [3, 2],
    Kanya: [3, 3],
  };

  const grid = Array.from({ length: 4 }, () =>
    Array(4).fill(null)
  );

  // Place each house by its Rashi.
  // Do not place by house number.
  houses.forEach((house) => {
    const rashi = normalizeRashi(house.rashi);
    const position = positions[rashi];

    if (position) {
      grid[position[0]][position[1]] = house;
    }
  });

  const ascendant =
    chart?.ascendant?.rashi ||
    houses.find((house) => Number(house.house_number) === 1)?.rashi;

  return (
    <div className="south-chart">
      {grid.map((row, rowIndex) =>
        row.map((house, colIndex) => (
          <div
            className="south-chart-cell"
            key={`${rowIndex}-${colIndex}`}
          >
            {house && (
              <ChartCell
                house={house}
                planets={house.planets || []}
                allPlanets={chart.planets || []}
                language={language}
                showHouse={true}
              />
            )}
          </div>
        ))
      )}

      <div className="south-chart-center">
        <strong>
          {language === "te"
            ? (chart.chart_type || "జన్మ కుండలి")
            : (chart.chart_type || "D1 RASHI CHART")}
        </strong>

        <span>
          {language === "te" ? "లగ్నం" : "Ascendant"}:{" "}
          {translateRashi(ascendant, language)}
        </span>
      </div>
    </div>
  );
}

/* =========================================
   PLANETARY POSITIONS TABLE
========================================= */

function PlanetTable({ planets, language }) {
  const headers =
    language === "te"
      ? [
          "గ్రహం",
          "రాశి",
          "డిగ్రీ",
          "నక్షత్రం",
          "పాదం",
          "భావం",
        ]
      : [
          "Planet",
          "Rashi",
          "Degree",
          "Nakshatra",
          "Pada",
          "House",
        ];

  return (
    <div className="planet-table-wrapper">
      <table className="planet-table">
        <thead>
          <tr>
            {headers.map((header) => (
              <th key={header}>{header}</th>
            ))}
          </tr>
        </thead>

        <tbody>
          {planets.map((planet) => (
            <tr key={planet.planet}>
              <td>
                {translatePlanet(planet.planet, language)}
              </td>

              <td>
                {translateRashi(planet.rashi, language)}
              </td>

              <td>
                {planet.degree_in_rashi !== null &&
                planet.degree_in_rashi !== undefined &&
                planet.degree_in_rashi !== ""
                  ? `${Number(planet.degree_in_rashi).toFixed(4)}°`
                  : "—"}
              </td>

              <td>
                {translateNakshatra(
                  planet.nakshatra,
                  language
                )}
              </td>

              <td>{planet.pada}</td>

              <td>{planet.house}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/* =========================================
   KUNDALI VIEWER
========================================= */

function KundaliViewer({ chart, divisionalCharts = {} }) {
  const [chartStyle, setChartStyle] = useState("south");
  const [language, setLanguage] = useState("en");
  const [selectedVarga, setSelectedVarga] = useState("D1");

  const vargaOptions = [
    ["D1", "Rashi"],
    ["D2", "Hora"],
    ["D3", "Drekkana"],
    ["D4", "Chaturthamsa"],
    ["D7", "Saptamsa"],
    ["D9", "Navamsa"],
    ["D10", "Dasamsa"],
    ["D12", "Dwadasamsa"],
    ["D16", "Shodasamsa"],
    ["D20", "Vimsamsa"],
    ["D24", "Chaturvimsamsa"],
    ["D27", "Saptavimsamsa"],
    ["D30", "Trimsamsa"],
    ["D40", "Khavedamsa"],
    ["D45", "Akshavedamsa"],
    ["D60", "Shashtiamsa"],
  ];

  const rawSelectedChart = selectedVarga === "D1"
    ? chart
    : divisionalCharts?.[selectedVarga];
  const selectedChart = prepareChartForDisplay(rawSelectedChart);

  if (!chart || !Array.isArray(chart.houses)) {
    return (
      <div className="chart-error">
        Chart data is not available in the API response.
      </div>
    );
  }

  if (!selectedChart || !Array.isArray(selectedChart.houses)) {
    return (
      <section className="chart-viewer">
        <div className="chart-error">
          {selectedVarga} data is not available. Please check that all 16 divisional charts were saved and returned by the API.
        </div>
        <div className="chart-controls">
          <div>
            <label>{language === "te" ? "విభాగ చార్ట్" : "Divisional Chart"}</label>
            <div
              className="chart-toggle"
              style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(58px, 1fr))", gap: "6px" }}
            >
              {vargaOptions.map(([key]) => (
                <button
                  key={key}
                  type="button"
                  className={selectedVarga === key ? "selected" : ""}
                  onClick={() => setSelectedVarga(key)}
                >
                  {key}
                </button>
              ))}
            </div>
          </div>
        </div>
      </section>
    );
  }

  const ascendant =
    selectedChart.ascendant?.rashi ||
    selectedChart.houses.find(
      (house) => Number(house.house_number) === 1
    )?.rashi;

  const isTelugu = language === "te";
  const chartTitle = selectedChart.chart_type || selectedVarga;

  return (
    <section className="chart-viewer">
      <div className="chart-viewer-heading">
        <div>
          <p className="eyebrow">ASTROVEDA / VEDIC DIVISIONAL CHARTS</p>
          <h2>
            {isTelugu ? `${selectedVarga} విభాగ చార్ట్` : chartTitle}
          </h2>
          <p>
            {isTelugu ? "లగ్నం" : "Ascendant"}: {" "}
            <strong>{translateRashi(ascendant, language)}</strong>
          </p>
        </div>

        <span className="chart-status">
          {selectedChart.calculation_status || "Calculated"}
        </span>
      </div>

      <div className="chart-controls" style={{ display: "block" }}>
        <div style={{ marginBottom: "14px" }}>
          <label>{isTelugu ? "విభాగ చార్ట్" : "Divisional Chart"}</label>
          <div
            className="chart-toggle"
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(64px, 1fr))",
              gap: "6px",
            }}
          >
            {vargaOptions.map(([key, name]) => (
              <button
                key={key}
                type="button"
                title={`${key} ${name}`}
                aria-pressed={selectedVarga === key}
                className={selectedVarga === key ? "selected" : ""}
                onClick={() => setSelectedVarga(key)}
              >
                {key}
              </button>
            ))}
          </div>
          <p style={{ marginTop: "7px", fontSize: "12px" }}>
            {vargaOptions.find(([key]) => key === selectedVarga)?.[1] || ""}
          </p>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "18px" }}>
          <div>
            <label>{isTelugu ? "చార్ట్ రకం" : "Chart Format"}</label>
            <div className="chart-toggle">
              <button
                type="button"
                className={chartStyle === "north" ? "selected" : ""}
                onClick={() => setChartStyle("north")}
              >
                North Indian
              </button>
              <button
                type="button"
                className={chartStyle === "south" ? "selected" : ""}
                onClick={() => setChartStyle("south")}
              >
                South Indian
              </button>
            </div>
          </div>

          <div>
            <label>{isTelugu ? "భాష" : "Language"}</label>
            <div className="chart-toggle">
              <button
                type="button"
                className={language === "en" ? "selected" : ""}
                onClick={() => setLanguage("en")}
              >
                English
              </button>
              <button
                type="button"
                className={language === "te" ? "selected" : ""}
                onClick={() => setLanguage("te")}
              >
                తెలుగు
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="chart-paper">
        {chartStyle === "north" ? (
          <NorthIndianChart chart={selectedChart} language={language} />
        ) : (
          <SouthIndianChart chart={selectedChart} language={language} />
        )}
      </div>

      <div className="chart-section-title">
        <h3>{isTelugu ? "గ్రహ స్థానాలు" : "Planetary Positions"}</h3>
        <p>
          {isTelugu
            ? "గ్రహాల రాశి, డిగ్రీ, నక్షత్రం మరియు పాద వివరాలు"
            : "Planetary sign, degree, Nakshatra and Pada details"}
        </p>
      </div>

      <PlanetTable
        planets={selectedChart.planets || []}
        language={language}
      />
    </section>
  );
}

/* =========================================
   MAIN APPLICATION
========================================= */

function App() {
  const [activePage, setActivePage] = useState("dashboard");

  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [locationResults, setLocationResults] = useState([]);
  const [locationSearchLoading, setLocationSearchLoading] = useState(false);
  const [showLocationResults, setShowLocationResults] = useState(false);
  const [selectedLocation, setSelectedLocation] = useState(null);

  // Search the Astroveda location API as the user types.
  useEffect(() => {
    const query = form.birth_place.trim();

    if (query.length < 2 || selectedLocation?.id) {
      setLocationResults([]);
      setShowLocationResults(false);
      return undefined;
    }

    const controller = new AbortController();
    const timeoutId = setTimeout(async () => {
      setLocationSearchLoading(true);

      try {
        const response = await fetch(
          `${API_URL}/locations/search?q=${encodeURIComponent(query)}&limit=10`,
          { signal: controller.signal }
        );

        if (!response.ok) {
          throw new Error("Location search failed.");
        }

        const data = await response.json();
        setLocationResults(data.locations || []);
        setShowLocationResults(true);
      } catch (err) {
        if (err.name !== "AbortError") {
          setLocationResults([]);
          setShowLocationResults(false);
        }
      } finally {
        if (!controller.signal.aborted) {
          setLocationSearchLoading(false);
        }
      }
    }, 300);

    return () => {
      clearTimeout(timeoutId);
      controller.abort();
    };
  }, [form.birth_place, selectedLocation]);

  const pageTitle =
    navigation.find(
      (item) => item.id === activePage
    )?.label || "Dashboard";

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
      ...(name === "birth_place"
        ? { latitude: "", longitude: "" }
        : {}),
    }));

    if (name === "birth_place") {
      setSelectedLocation(null);
      setShowLocationResults(true);
    }

    setError("");
  }

  function handleLocationSelect(location) {
    setSelectedLocation(location);
    setForm((previous) => ({
      ...previous,
      birth_place: [
        location.name,
        location.district,
        location.state,
        location.country,
      ].filter(Boolean).join(", "),
      latitude: String(location.latitude),
      longitude: String(location.longitude),
      timezone: location.country_code === "IN"
        ? "+05:30"
        : previous.timezone,
    }));
    setLocationResults([]);
    setShowLocationResults(false);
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

    if (
      !/^[+-](0\d|1[0-4]):[0-5]\d$/.test(
        form.timezone
      )
    ) {
      setError(
        "Enter a valid timezone offset, for example +05:30."
      );
      return;
    }

    const latitude = Number(form.latitude);
    const longitude = Number(form.longitude);

    if (
      !Number.isFinite(latitude) ||
      latitude < -90 ||
      latitude > 90
    ) {
      setError(
        "Latitude must be between -90 and 90."
      );
      return;
    }

    if (
      !Number.isFinite(longitude) ||
      longitude < -180 ||
      longitude > 180
    ) {
      setError(
        "Longitude must be between -180 and 180."
      );
      return;
    }

    const requestBody = {
      birth_datetime:
        `${form.birth_date}T${form.birth_time}${form.timezone}`,
      latitude,
      longitude,
      birth_place: form.birth_place.trim(),
      ayanamsha_mode: form.ayanamsha_mode,
    };

    setLoading(true);

    try {
      const response = await fetch(
        `${API_URL}/birth-chart`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(requestBody),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
          "Unable to calculate the birth chart."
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

      {/* SIDEBAR */}

      <aside className="sidebar">
        <div className="brand">
          <div className="brand-symbol">ॐ</div>

          <div>
            <h1>Astroveda</h1>
            <span>VEDIC ASTROLOGY</span>
          </div>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-heading">
            WORKSPACE
          </p>

          <nav>
            {navigation.map((item) => (
              <button
                type="button"
                key={item.id}
                className={`nav-item ${
                  activePage === item.id
                    ? "active"
                    : ""
                }`}
                onClick={() =>
                  setActivePage(item.id)
                }
              >
                <span className="nav-icon">
                  {item.icon}
                </span>

                {item.label}
              </button>
            ))}
          </nav>
        </div>

        <div className="sidebar-footer">
          <div className="footer-symbol">✧</div>
          <p>Astroveda</p>
          <span>
            Vedic Knowledge. Precise Calculations.
          </span>
          <small>Version 1.0.0</small>
        </div>
      </aside>

      {/* MAIN CONTENT */}

      <main className="main-content">

        <header className="topbar">
          <div>
            <p className="breadcrumb">
              ASTROVEDA / WORKSPACE
            </p>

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
                <p className="eyebrow">
                  VEDIC ASTROLOGY PLATFORM
                </p>

                <h1>Welcome to Astroveda</h1>

                <p>
                  Explore birth charts, planetary positions,
                  divisional charts and Vimshottari Dasha.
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
                  <p>
                    Access the main features of Astroveda.
                  </p>
                </div>
              </div>

              <div className="feature-grid">

                <button
                  className="feature-card"
                  onClick={() =>
                    setActivePage("new-chart")
                  }
                >
                  <span className="feature-icon">✧</span>
                  <h3>Create New Kundali</h3>
                  <p>
                    Enter birth details and calculate a Vedic birth chart.
                  </p>
                  <span className="feature-link">
                    Create chart →
                  </span>
                </button>

                <button
                  className="feature-card"
                  onClick={() =>
                    setActivePage("saved-charts")
                  }
                >
                  <span className="feature-icon">▤</span>
                  <h3>Saved Kundalis</h3>
                  <p>
                    Access previously calculated and saved birth charts.
                  </p>
                  <span className="feature-link">
                    View charts →
                  </span>
                </button>

                <button
                  className="feature-card"
                  onClick={() =>
                    setActivePage("divisional")
                  }
                >
                  <span className="feature-icon">◈</span>
                  <h3>Divisional Charts</h3>
                  <p>
                    Explore D1 to D60 divisional chart calculations.
                  </p>
                  <span className="feature-link">
                    Explore Vargas →
                  </span>
                </button>

                <button
                  className="feature-card"
                  onClick={() =>
                    setActivePage("dasha")
                  }
                >
                  <span className="feature-icon">◷</span>
                  <h3>Vimshottari Dasha</h3>
                  <p>
                    Explore Mahadasha and Antardasha periods.
                  </p>
                  <span className="feature-link">
                    View Dasha →
                  </span>
                </button>

              </div>
            </section>

            <section className="information-panel">
              <div>
                <span className="information-icon">☼</span>

                <div>
                  <h3>Astroveda Calculation Engine</h3>

                  <p>
                    Powered by JPL DE440s ephemeris,
                    ERFA astronomical calculations and
                    the Vedic Lahiri system.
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
                <span className="form-heading-icon">
                  ✧
                </span>

                <h2>Create New Kundali</h2>

                <p>
                  Enter accurate birth details to calculate your Vedic birth chart.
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
                        onFocus={() => {
                          if (form.birth_place.trim().length >= 2) {
                            setShowLocationResults(true);
                          }
                        }}
                        placeholder="Search city, town or village"
                        autoComplete="off"
                        required
                      />

                      {locationSearchLoading && (
                        <small>Searching locations...</small>
                      )}

                      {showLocationResults && locationResults.length > 0 && (
                        <div
                          role="listbox"
                          aria-label="Birthplace search results"
                          style={{
                            position: "relative",
                            zIndex: 20,
                            marginTop: "6px",
                            border: "1px solid #d8deea",
                            borderRadius: "10px",
                            background: "#ffffff",
                            boxShadow: "0 8px 24px rgba(20, 35, 60, 0.12)",
                            maxHeight: "240px",
                            overflowY: "auto",
                          }}
                        >
                          {locationResults.map((location) => (
                            <button
                              key={location.id}
                              type="button"
                              role="option"
                              aria-selected="false"
                              title={`${[location.name, location.district, location.state, location.country].filter(Boolean).join(", ")}\nLatitude: ${location.latitude}\nLongitude: ${location.longitude}\nTimezone: ${location.timezone || "Not available"}`}
                              aria-label={`${location.name}, ${[location.district, location.state, location.country].filter(Boolean).join(", ")}; latitude ${location.latitude}; longitude ${location.longitude}`}
                              onClick={() => handleLocationSelect(location)}
                              style={{
                                display: "block",
                                width: "100%",
                                padding: "11px 14px",
                                border: 0,
                                borderBottom: "1px solid #edf0f5",
                                background: "#ffffff",
                                color: "#243047",
                                textAlign: "left",
                                cursor: "pointer",
                              }}
                            >
                              <strong>{location.name}</strong>
                              <span style={{ display: "block", fontSize: "12px", color: "#68758a", marginTop: "3px" }}>
                                {[location.district, location.state, location.country].filter(Boolean).join(", ")}
                              </span>
                            </button>
                          ))}
                        </div>
                      )}

                      {selectedLocation && (
                        <small style={{ color: "#16804a" }}>
                          Location selected · {selectedLocation.timezone}
                        </small>
                      )}

                      {!selectedLocation && form.birth_place.trim().length >= 2 && !locationSearchLoading && locationResults.length === 0 && (
                        <small>Select a matching result when available. Manual coordinates are also supported.</small>
                      )}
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
                  <div
                    className="form-error"
                    role="alert"
                  >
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
                      setSelectedLocation(null);
                      setLocationResults([]);
                      setShowLocationResults(false);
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

              {/* CALCULATION RESULT */}

              {result && (
                <section className="result-panel">

                  <div className="result-success">
                    <span>✓</span>

                    <div>
                      <h3>
                        Kundali Generated Successfully
                      </h3>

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
                        {result.chart?.ascendant?.rashi || "Not available"}
                      </span>
                    </p>

                    <p>
                      <strong>Planets:</strong>
                      <span>
                        {result.chart?.planets?.length ?? 0}
                      </span>
                    </p>

                  </div>

                  {result.chart && (
                    <KundaliViewer
                      chart={result.chart}
                      divisionalCharts={result.divisional_charts || {}}
                    />
                  )}

                  <button
                    type="button"
                    className="secondary-button"
                    onClick={() =>
                      setActivePage("saved-charts")
                    }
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

                <span className="placeholder-icon">
                  ✧
                </span>

                <h2>{pageTitle}</h2>

                <p>
                  This workspace is being prepared.
                  It will be connected to the Astroveda calculation API.
                </p>

                <button
                  className="primary-button"
                  onClick={() =>
                    setActivePage("dashboard")
                  }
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

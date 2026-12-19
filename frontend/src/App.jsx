import { useEffect, useState } from "react";
import { API_BASE_URL, fetchHealthStatus } from "./api/client.js";

function App() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;

    fetchHealthStatus()
      .then((data) => {
        if (isMounted) {
          setHealth(data);
          setError("");
        }
      })
      .catch(() => {
        if (isMounted) {
          setError(`Cannot reach backend API at ${API_BASE_URL}`);
        }
      })
      .finally(() => {
        if (isMounted) {
          setLoading(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <main className="foundation-shell">
      <section className="foundation-card">
        <h1>Data Storage Analysis</h1>
        <p className="foundation-subtitle">
          Phase 1 project foundation — React frontend connected to FastAPI.
        </p>

        <div className="status-box" aria-live="polite">
          <div className="status-row">
            <span className="status-label">Frontend</span>
            <span className="status-badge status-ok">Ready</span>
          </div>
          <div className="status-row">
            <span className="status-label">Backend API</span>
            <span
              className={`status-badge ${
                loading ? "" : error ? "status-error" : "status-ok"
              }`}
            >
              {loading ? "Checking..." : error ? "Offline" : "Connected"}
            </span>
          </div>
          <div className="status-row">
            <span className="status-label">PostgreSQL</span>
            <span
              className={`status-badge ${
                loading || error
                  ? "status-warn"
                  : health?.database === "connected"
                    ? "status-ok"
                    : "status-warn"
              }`}
            >
              {loading
                ? "Checking..."
                : error
                  ? "Unknown"
                  : health?.database === "connected"
                    ? "Connected"
                    : "Unreachable"}
            </span>
          </div>
          {error ? (
            <div className="status-row">
              <span className="status-error">{error}</span>
            </div>
          ) : null}
        </div>
      </section>
    </main>
  );
}

export default App;

import { useEffect, useState } from "react";
import "./App.css";
import Detection from "./pages/Detection";
import History from "./pages/History";
import DiseaseLibrary from "./pages/DiseaseLibrary";
import { checkApiHealth, getDetectionHistory } from "./services/api";

function App() {
  const [apiStatus, setApiStatus] = useState("checking");
  const [currentPage, setCurrentPage] = useState("dashboard");
  const [detections, setDetections] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyError, setHistoryError] = useState("");
  const [librarySearch, setLibrarySearch] = useState("");

  // check wether fastapi backend is running
  useEffect( () => {
    checkApiHealth().then((data) =>{
      setApiStatus(data?.status === "healthy" ? "online" : "offline");
    });
  }, []);

  useEffect(() => {
    async function loadDashboardData() {
      try {
        const data = await getDetectionHistory();
        setDetections(data);
      } catch (error) {
        console.error("Dashboard history error:", error);
        setHistoryError(error.message);
      } finally {
        setHistoryLoading(false);
      }
  }

  loadDashboardData();
  }, [])

  const totalDetections = detections.length;

  const healthyCount = detections.filter((detection) =>
    detection.predicted_class.toLowerCase().includes("healthy")
  ).length;

  const diseasedCount = totalDetections - healthyCount;

  const recentDetections = detections.slice(0, 3);

  return (
    <div className="app-container">
      {/* sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">🌿</div>
          <div>
            <h2>PlantCare</h2>
            <span>AI Agriculture</span>
          </div>
        </div>

        <div className="menu-labe">WORKSPACE</div>

        <nav className="navigation">
          <a href="#dashboard" 
          className={`nav-item ${currentPage === "dashboard" ? "active" : ""}`}
          onClick={(e) =>{
            e.preventDefault();
            setCurrentPage("dashboard");
          }}>
            <span>▦</span> Dashboard
          </a>

          <a href="#detection" 
          className={`nav-item ${currentPage === "detection" ? "active" : ""}`}
          onClick={(e) =>{
            e.preventDefault();
            setCurrentPage("detection");
          }}>
            <span>⌕</span> Disease Detection
          </a>

          <a href="#history" 
          className={`nav-item ${currentPage === "history" ? "active" : ""}`}
          onClick={(e) => {
            e.preventDefault();
            setCurrentPage("history")
          }}>
            <span>◷</span> History
          </a>

          <a
          href="#disease-library"
          className={`nav-item ${currentPage === "disease-library" ? "active" : ""}`}
          onClick={(e) => {
            e.preventDefault();
            setCurrentPage("disease-library");
          }}
        >
          <span>✿</span> Disease Library
        </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="user-card">
            <div className="avatar">PC</div>
            <div>
              <strong>PlantCare User</strong>
              <span>Project Workspace</span>
            </div>
          </div>
        </div>
      </aside>

      {/* main content */}
      
<main className="main-content">
  {currentPage === "detection" ? (
    <Detection 
      onOpenDiseaseLibrary={(diseaseName) => {
        setLibrarySearch(diseaseName);
        setCurrentPage("disease-library");
      }}
    />
  ) : currentPage === "history" ? (
    <History />
  ) : currentPage === "disease-library" ? (
    <DiseaseLibrary 
      initialSearch={librarySearch}
    />
  ) : (
    <>
      <header className="topbar">
        <div>
          <p className="breadcrumb">Workspace / Dashboard</p>
          <h1>Dashboard</h1>
        </div>

        <div className="system-status">
          <span className={`status-dot ${apiStatus}`}></span>
          API: {apiStatus}
        </div>
      </header>

      <section className="welcome-section">
        <div>
          <p className="eyebrow">PLANTCARE AI PLATFORM</p>
          <h2>Welcome to PlantCare AI</h2>
          <p>
            Intelligent plant disease detection powered by deep learning.
          </p>
        </div>
      </section>

      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon green">🌿</div>
          <p>Total predictions</p>
          <h2>{historyLoading ? "..." : totalDetections}</h2>
          <span>Since application launch</span>
        </div>

        <div className="stat-card">
          <div className="stat-icon green">🌱</div>
          <p>Healthy plants</p>
          <h2>{historyLoading ? "..." : healthyCount}</h2>
          <span>Healthy leaf predictions</span>
        </div>

        <div className="stat-card">
          <div className="stat-icon orange">⚠️</div>
          <p>Diseased plants</p>
          <h2>{historyLoading ? "..." : diseasedCount}</h2>
          <span>Disease detections</span>
        </div>

        <div className="stat-card">
          <div className="stat-icon blue">🧠</div>
          <p>AI Model</p>
          <h2>MobileNetV2</h2>
          <span>Transfer Learning</span>
        </div>

        <div className="stat-card">
          <div className="stat-icon orange">🍅</div>
          <p>Plant categories</p>
          <h2>10</h2>
          <span>Tomato leaf classes</span>
        </div>

        <div className="stat-card">
          <div className="stat-icon purple">⚡</div>
          <p>Backend status</p>
          <h2>{apiStatus === "online" ? "Online" : "Offline"}</h2>
          <span>FastAPI connection</span>
        </div>
      </section>

      <section className="detection-section">
        <div>
          <span className="eyebrow">AI-POWERED ANALYSIS</span>
          <h2>Detect plant diseases</h2>
          <p>
            Upload a photograph of a tomato leaf to identify potential
            diseases using our AI model.
          </p>
          <button className="primary-button"
          onClick={() => setCurrentPage("detection")}>
            Start Disease Detection
          </button>
        </div>

        <div className="plant-illustration">🌱</div>
      </section>

      <section className="bottom-grid">
        <div className="info-card" id="history">
          <h3>Recent Predictions</h3>

          {historyLoading ? (
            <p>Loading recent predictions...</p>
          ) : historyError ? (
            <p>{historyError}</p>
          ) : recentDetections.length === 0 ? (
            <p>No predictions yet. Start by analyzing a plant image.</p>
          ) : (
            <div className="recent-predictions">
              {recentDetections.map((detection) => {
                const isHealthy = detection.predicted_class
                  .toLowerCase()
                  .includes("healthy");

                const diseaseName = detection.predicted_class
                  .replace("Tomato___", "")
                  .replaceAll("_", " ")
                  .replace(/\s+/g, " ")
                  .trim()
                  .replace(/\b\w/g, (char) => char.toUpperCase());

                return (
                  <div className="recent-prediction-item" key={detection.id}>
                    <div>
                      <strong>{detection.filename}</strong>
                      <p>{diseaseName}</p>
                      <small>
                        {new Date(detection.created_at).toLocaleString()}
                      </small>
                    </div>

                    <span className={`history-status ${isHealthy ? "healthy" : "diseased"}`}>
                      {isHealthy ? "Healthy" : "Disease detected"}
                    </span>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        <div className="info-card" id="diseases">
          <h3>Supported diseases</h3>
          <p>
            The app will recognize 10 tomato leaf categories, including healthy leaves.
          </p>
        </div>
      </section>

      <footer>PlantCare AI 2026</footer>
    </>
  )}
</main>

    </div>
  );
}

export default App;

import { useEffect, useState } from "react";
import { getDetectionHistory } from "../services/api";

function formatDiseaseName(disease) {
    return disease
        .replace("Tomato___", "")
        .replaceAll("_", " ")
        .replace(/\s+/g, " ")
        .trim()
        .replace(/\b\w/g, (char) => char.toUpperCase());
}

function History() {
    const [detections, setDetections] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadHistory() {
            try {
                const data = await getDetectionHistory();
                setDetections(data);
            } catch (error) {
                console.error("History loading error:", error);
                setError(error.message);
            } finally {
                setLoading(false);
            }
        }

        loadHistory();
    }, []);

    if (loading) {
        return (
            <div className="page-content">
                <p>Loading detection history...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="page-content">
                <p className="history-error">Error: {error}</p>
            </div>
        );
    }

    return (
        <div className="page-content history-page">

            <div className="history-header">
                <div>
                    <h1>Detection History</h1>
                    <p>Track and review your previous plant disease detections.</p>
                </div>
            </div>

            <div className="history-stats">
                <div className="history-stat-card">
                    <div className="history-stat-icon">📊</div>
                    <div>
                        <p>Total detections</p>
                        <h2>{detections.length}</h2>
                    </div>
                </div>
            </div>

            <div className="history-section">
                <div className="history-section-header">
                    <h2>Previous Analyses</h2>
                    <span>{detections.length} records</span>
                </div>

                {detections.length === 0 ? (
                    <div className="history-empty">
                        <div>🌱</div>
                        <h3>No detections yet</h3>
                        <p>Your plant analysis results will appear here.</p>
                    </div>
                ) : (
                    <div className="history-table-wrapper">
                        <table className="history-table">
                            <thead>
                                <tr>
                                    <th>Image</th>
                                    <th>Detected disease</th>
                                    <th>Confidence</th>
                                    <th>Date</th>
                                    <th>Status</th>
                                </tr>
                            </thead>

                            <tbody>
                                {detections.map((detection) => {
                                    const isHealthy =
                                        detection.predicted_class.includes("healthy");

                                    return (
                                        <tr key={detection.id}>
                                            <td className="history-filename">
                                                🖼️ {detection.filename}
                                            </td>

                                            <td>
                                                {formatDiseaseName(
                                                    detection.predicted_class
                                                )}
                                            </td>

                                            <td>
                                                <div className="history-confidence">
                                                    <span>
                                                        {(detection.confidence * 100).toFixed(2)}%
                                                    </span>
                                                    <div className="confidence-track">
                                                        <div
                                                            className="confidence-fill"
                                                            style={{
                                                                width: `${detection.confidence * 100}%`
                                                            }}
                                                        />
                                                    </div>
                                                </div>
                                            </td>

                                            <td>
                                                {new Date(
                                                    detection.created_at
                                                ).toLocaleString()}
                                            </td>

                                            <td>
                                                <span className={
                                                    `history-status ${
                                                        isHealthy ? "healthy" : "diseased"
                                                    }`
                                                }>
                                                    {isHealthy ? "Healthy" : "Disease detected"}
                                                </span>
                                            </td>
                                        </tr>
                                    );
                                })}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>
        </div>
    );
}

export default History;

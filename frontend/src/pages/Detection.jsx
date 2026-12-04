import { useEffect, useState } from "react";
import { predictImage } from "../services/api";

function Detection({ onOpenDiseaseLibrary}){
    const[selectedImage, setSelectedImage] = useState(null);
    const [preview, setPreview] = useState(null);
    const [error, setError] = useState("");
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);

    //display preview when the user selects an image
    useEffect(() =>{
        if(!selectedImage){
            setPreview(null);
            return;
        }

        const imageUrl = URL.createObjectURL(selectedImage);
        setPreview(imageUrl);

        return () => URL.revokeObjectURL(imageUrl);
    }, [selectedImage]);

    //image selection
    const handleImageChange = (event) => {
        const file = event.target.files[0];

        setError("");
        setResult(null);

        if(!file) return;

        if (!["image/jpeg", "image/png"].includes(file.type)) {
            setError("please select a JPG or PNG image.");
            setSelectedImage(null);
            return;
        }

        if (file.size > 10*1024 *1024){
            setError("image size must be less than 10 MB");
            setSelectedImage(null);
            return;
        }

        setSelectedImage(file);
    };

    const removeImage = () =>{
        setSelectedImage(null);
        setResult(null);
        setError("");
    };

    const handleAnalyze = async () =>{
        if (!selectedImage) return;

        setLoading(true);
        setError("");
        setResult(null);
    

    try {
        const prediction = await predictImage(selectedImage);
        setResult(prediction);
    } catch (err){
        console.error("Prediction error:", err);
        setError(err.message || "An error occured during image analysis.");
    } finally {
        setLoading(false);
    }

};

    // convert model class names into readable labels
    const formatClassName = (className) => {
        return className
            .replace("Tomato___", "")
            .replaceAll("_", " ")
            .replace("Two spotted spider mite", "Two-spotted spider mite")
            .replace(/^./, char => char.toUpperCase());
    };
    // convert library search name to a readable format
    const getLibrarySearchName = (className) => {
        if (className.includes("Spider_mites")) {
            return "Spider mites"
        }
        return formatClassName(className);
    }

    // convert confidence into percentage
    const formatConfidence = (confidence) => {
    const percentage = confidence * 100;

    if (percentage > 0 && percentage < 0.01) {
        return "<0.01%";
    }

    return percentage.toFixed(2) + "%";
    };

    return (
        <div className="detection-page">
            <div className="page-heading">
                <div>
                    <p className="eybrow">AI-POWERED ANALYSIS</p>
                    <h2>Disease detection</h2>
                    <p>
                        Upload a tomato leaf image to prepare it for disease analysis.
                    </p>
                </div>
            </div>

            <div className="upload-card">
                <div className="upload-heading">
                    <h3>Upload a leaf image</h3>
                    <p>Choose a clear photograph of a tomato leaf.</p>
                </div>

                {!preview ? (
                    <label className="upload-area">
                        <div className="upload-icon">⬆️</div>
                        <h3>Choose an image</h3>
                        <p>Click here to browse computer</p>
                        <span>PNG, JPG, or JPEG - Maximum 10 MB</span>

                        <input 
                            type="file"
                            accept="image/png,image/jpeg,image/jpg"
                            onChange={handleImageChange}
                            hidden />
                    </label>
                ) : (
                    <div className="preview-container">
                        <img src={preview} alt="Selected tomato leaf" className="image-preview" />

                        <div className="preview-details">
                            <h3>Image selected successfully</h3>
                            <p>{selectedImage?.name}</p>
                            <p>
                                {selectedImage
                                ? (selectedImage.size / (1024 * 1024)).toFixed(2) : "0.00"} MB
                            </p>

                            <button className="secondary-button" onClick={removeImage} disabled={loading}>
                                Remove image
                            </button>
                        </div>
                    </div>
                )}

                {error && <p className="error-message">{error}</p>}

                <div className="upload-actions">
                    <button className="primary-button" 
                    disabled={!selectedImage ||loading} 
                    onClick={handleAnalyze}>
                        Analyze image
                    </button>
                </div>
            </div>

            {loading && (
                <div className="instructions-card">
                    <p>The AI model is analyzing your tomato leaf image. Please wait...</p>
                </div>
            )}

            

            {result && (
                <div className={`results-card ${
                    result.predicted_class === "Tomato___healthy"
                        ? "healthy-result"
                        : "disease-result"
                }`}>

                    <div className="results-header">
                        <h3>AI Analysis Results</h3>

                        <span className="result-status">
                            {result.predicted_class === "Tomato___healthy"
                                ? "Healthy leaf"
                                : "Disease detected"}
                        </span>
                    </div>

                    <div className="results-layout">

                        {/* Uploaded image */}
                        <div className="result-image-section">
                            <h4>Analyzed Image</h4>

                            <div className="result-image-container">
                                <img
                                    src={preview}
                                    alt="Analyzed tomato leaf"
                                    className="result-image"
                                />
                            </div>

                            <div className="result-image-info">
                                <strong>{selectedImage?.name}</strong>
                                <span>
                                    {(selectedImage.size / (1024 * 1024)).toFixed(2)} MB
                                </span>
                            </div>
                        </div>

                        {/* AI prediction results */}
                        <div className="result-details">

                            <div className="result-main">
                                <div className="result-icon">
                                    {result.predicted_class === "Tomato___healthy"
                                        ? "🌿"
                                        : "🔬"}
                                </div>

                                <div>
                                    <p>Detected condition</p>
                                    <h2>{formatClassName(result.predicted_class)}</h2>
                                </div>
                            </div>

                            <div className="confidence-section">
                                <div className="confidence-heading">
                                    <span>Prediction confidence</span>
                                    <strong>{formatConfidence(result.confidence)}</strong>
                                </div>

                                <div
                                    className="confidence-track"
                                    role="progressbar"
                                    aria-label="Prediction confidence"
                                    aria-valuenow={result.confidence * 100}
                                    aria-valuemin="0"
                                    aria-valuemax="100"
                                >
                                    <div
                                        className="confidence-fill"
                                        style={{
                                            width: `${Math.min(100, Math.max(0, result.confidence * 100))}%`
                                        }}
                                    />
                                </div>
                            </div>

                            <h4 className="predictions-heading">
                                Top 3 predictions
                            </h4>

                            {result.top_predictions.map((prediction, index) => (
                                <div className="prediction-item" key={prediction.class_name}>
                                    <div className="prediction-info">
                                        <span>
                                            {index + 1}. {formatClassName(prediction.class_name)}
                                        </span>

                                        <strong>
                                            {formatConfidence(prediction.confidence)}
                                        </strong>
                                    </div>

                                    <div className="prediction-track">
                                        <div
                                            className="prediction-fill"
                                            style={{
                                                width: `${Math.min(100, Math.max(0, prediction.confidence * 100))}%`
                                            }}
                                        />
                                    </div>
                                </div>
                            ))}

                        </div>
                    </div>

                    <div className="result-note">
                        <strong>Note:</strong> This result is an AI-generated prediction.
                        Confidence indicates the model's score for its predicted class,
                        not a guarantee of diagnosis. Consult an agricultural specialist
                        if you need confirmation.
                    </div>

                    <button className="primary-button learn-disease-button"
                    onClick={() => {
                        onOpenDiseaseLibrary(
                            getLibrarySearchName(result.predicted_class)
                        );
                    }}>
                        Learn about this condition
                    </button>

                    <button
                        className="secondary-button analyze-again-button"
                        onClick={() => {
                            setSelectedImage(null);
                            setResult(null);
                            setError("");
                        }}
                    >
                        Analyze another image
                    </button>

                </div>
            )}

            <div className="instructions-card">
                <h3>Tips for a better result</h3>

                <ul>
                    <li>Take a clear and focused picture.</li>
                    <li>Make sure the leaf is visible.</li>
                    <li>Avoid very dark or blurry images.</li>
                    <li>Try to photograph one leaf at a time.</li>
                </ul>
            </div>
        </div>
    );
}

export default Detection;
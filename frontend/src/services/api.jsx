const API_URL = "http://127.0.0.1:8000";

export async function checkApiHealth() {
    try{
        const response = await fetch(`${API_URL}/health`);

        if (!response.ok){
            throw new Error("API connection failed");
        }

        return await response.json();
    } catch (error) {
        console.error("API health check failed: ", error);
        return null;
    }
}

// send an image to the AI model for disease prediction
export async function predictImage(imageFile) {
    const formData = new FormData();
    
    // the backend expects the uploaded image under the field name "file"
    formData.append("file", imageFile);

    const response = await fetch(`${API_URL}/api/predict`, {
        method: "POST",
        body: formData
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Image analysis failed");
    }

    return data;
}

// retrieve all previous detections from the backend
export async function getDetectionHistory() {
    const response = await fetch(`${API_URL}/api/history`);

    if (!response.ok) {
        throw new Error("Failed to retrieve detection history.");
    }

    return await response.json();
}

export default API_URL;
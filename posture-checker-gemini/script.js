const videoElement = document.getElementById('webcam');
const canvasElement = document.getElementById('canvas');
const canvasCtx = canvasElement.getContext('2d');
const feedbackText = document.getElementById('feedback-text');
const captureBtn = document.getElementById('capture-btn');
const loadingSpinner = document.getElementById('loading-spinner');

let latestLandmarks = null;

function onResults(results) {
    latestLandmarks = results.poseLandmarks;

    canvasCtx.save();
    canvasCtx.clearRect(0, 0, canvasElement.width, canvasElement.height);

    // Draw landmarks
    if (results.poseLandmarks) {
        drawConnectors(canvasCtx, results.poseLandmarks, POSE_CONNECTIONS, { color: '#00FF00', lineWidth: 1 });
        drawLandmarks(canvasCtx, results.poseLandmarks, { color: '#FF0000', lineWidth: 0.4 ,radius: 2 } );
    }

    canvasCtx.restore();
}

async function sendLandmarksToBackend(landmarks) {
    if (!landmarks) {
        feedbackText.textContent = 'No posture data to capture.';
        return;
    }

    captureBtn.disabled = true;
    loadingSpinner.style.display = 'block';
    feedbackText.textContent = '';

    try {
        const response = await fetch('/api/check_posture', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ landmarks }),
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        feedbackText.textContent = data.feedback;
    } catch (error) {
        console.error('Error sending landmarks to backend:', error);
        feedbackText.textContent = 'Error getting feedback from the server.';
    } finally {
        captureBtn.disabled = false;
        loadingSpinner.style.display = 'none';
    }
}

captureBtn.addEventListener('click', () => {
    sendLandmarksToBackend(latestLandmarks);
});

const holistic = new Holistic({
    locateFile: (file) => {
        return `https://cdn.jsdelivr.net/npm/@mediapipe/holistic/${file}`;
    }
});

holistic.setOptions({
    modelComplexity: 1,
    smoothLandmarks: true,
    enableSegmentation: true,
    smoothSegmentation: true,
    refineFaceLandmarks: true,
    minDetectionConfidence: 0.5,
    minTrackingConfidence: 0.5
});

holistic.onResults(onResults);

const camera = new Camera(videoElement, {
    onFrame: async () => {
        await holistic.send({ image: videoElement });
    },
    width: 640,
    height: 480
});
camera.start();

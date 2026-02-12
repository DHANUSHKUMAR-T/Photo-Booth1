const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const countdownEl = document.getElementById('countdown');
const flashEl = document.getElementById('flash');

// Start Webcam
navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => { video.srcObject = stream; startBoothSequence(); })
    .catch(err => console.error("Camera error:", err));

async function startBoothSequence() {
    for (let i = 1; i <= 3; i++) {
        await runCountdown(3);
        triggerFlash();
        captureAndUpload(i);
        await new Promise(r => setTimeout(r, 1000)); // Pause between shots
    }
    
    // After 3 photos, trigger email
    countdownEl.innerText = "Processing & Emailing...";
    const res = await fetch('/send-email', { method: 'POST' });
    if (res.ok) window.location.href = '/success';
}

function runCountdown(seconds) {
    return new Promise(resolve => {
        let count = seconds;
        countdownEl.innerText = count;
        let timer = setInterval(() => {
            count--;
            if (count > 0) {
                countdownEl.innerText = count;
            } else {
                countdownEl.innerText = "Smile 😄";
                clearInterval(timer);
                setTimeout(resolve, 500);
            }
        }, 1000);
    });
}

function triggerFlash() {
    flashEl.style.display = 'block';
    setTimeout(() => flashEl.style.display = 'none', 150);
}

function captureAndUpload(num) {
    const context = canvas.getContext('2d');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    const dataURL = canvas.toDataURL('image/png');
    
    fetch('/upload', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ image: dataURL, photo_num: num })
    });
}
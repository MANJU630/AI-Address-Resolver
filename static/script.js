let map = null;
let marker = null;

const addressInput = document.getElementById("address");
const resolveBtn = document.getElementById("resolveBtn");
const loader = document.getElementById("loader");
const resultCard = document.getElementById("resultCard");
const loadingText = document.getElementById("loadingText");

const loadingSteps = [
    "🤖 Parsing Address...",
    "📍 Detecting Location...",
    "🌍 Finding Coordinates...",
    "📮 Validating Pincode...",
    "🧠 Calculating Confidence..."
];

resolveBtn.addEventListener("click", resolveAddress);

async function resolveAddress() {

    const address = addressInput.value.trim();

    if (address === "") {
        alert("Please enter an address.");
        return;
    }

    loader.style.display = "block";
    resultCard.style.display = "none";
    resolveBtn.disabled = true;

    let step = 0;

    loadingText.innerHTML = loadingSteps[0];

    const loadingInterval = setInterval(() => {

        step++;

        loadingText.innerHTML =
            loadingSteps[step % loadingSteps.length];

    }, 800);

    try {

        const response = await fetch("/resolve", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                address: address
            })

        });

        const data = await response.json();

        clearInterval(loadingInterval);

        loader.style.display = "none";

        resolveBtn.disabled = false;

        if (!data.success) {

            alert(data.message);

            return;

        }

        displayResult(data);

    }

    catch (error) {

        clearInterval(loadingInterval);

        loader.style.display = "none";

        resolveBtn.disabled = false;

        alert(error);

    }

}
function displayResult(data) {

    resultCard.style.display = "block";

    const parsed = data.parsed_address || {};

    document.getElementById("house").innerText =
        parsed.house_number || "-";

    document.getElementById("building").innerText =
        parsed.building || "-";

    document.getElementById("street").innerText =
        parsed.street || "-";

    document.getElementById("landmark").innerText =
        parsed.landmark || "-";

    document.getElementById("locality").innerText =
        parsed.locality || "-";

    document.getElementById("city").innerText =
        parsed.city || "-";

    document.getElementById("district").innerText =
        parsed.district || "-";

    document.getElementById("state").innerText =
        parsed.state || "-";

    document.getElementById("pincode").innerText =
        parsed.pincode || "-";

    animateConfidence(data.confidence);

    updateEvidence(data.confidence);

    updateSummary(data);

    updateQuality(data.confidence);

    updateMap(data.geocode);

}
function animateConfidence(confidenceData) {

    const score = Number(confidenceData.score) || 0;

    const scoreElement = document.getElementById("confidenceScore");
    const bar = document.getElementById("confidenceBar");
    const level = document.getElementById("confidenceLevel");

    level.innerText = confidenceData.level || "";

    let current = 0;

    const animation = setInterval(() => {

        current++;

        scoreElement.innerText = current + "%";
        bar.style.width = current + "%";

        if (current >= score) {
            clearInterval(animation);
        }

    }, 15);

}

function updateEvidence(confidenceData) {

    const evidenceList = document.getElementById("evidenceList");

    evidenceList.innerHTML = "";

    if (!confidenceData.evidence) return;

    confidenceData.evidence.forEach(item => {

        const li = document.createElement("li");

        li.innerText = item;

        evidenceList.appendChild(li);

    });

}

function updateSummary(data) {

    const summary = document.getElementById("summary");

    summary.innerHTML =
        `The address was successfully parsed with <b>${data.confidence.score}%</b> confidence.
        The detected location is <b>${data.parsed_address.city}, ${data.parsed_address.state}</b>.`;

}
function updateMap(geocode) {

    if (!geocode || !geocode.success) {

        document.getElementById("lat").innerText = "-";
        document.getElementById("lon").innerText = "-";

        if (map) {
            map.remove();
            map = null;
        }

        return;
    }

    const lat = geocode.latitude;
    const lon = geocode.longitude;

    document.getElementById("lat").innerText = lat;
    document.getElementById("lon").innerText = lon;

    document.getElementById("mapBtn").href =
        `https://www.google.com/maps?q=${lat},${lon}`;

    if (map) {
        map.remove();
    }

    map = L.map("map").setView([lat, lon], 16);

    L.tileLayer(
        "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
        {
            attribution: "&copy; OpenStreetMap contributors"
        }
    ).addTo(map);

    marker = L.marker([lat, lon]).addTo(map);

}


function updateQuality(confidenceData) {

    const checksContainer =
        document.getElementById("qualityChecks");

    const scoreElement =
        document.getElementById("qualityScore");

    const bar =
        document.getElementById("qualityBar");

    const recommendation =
        document.getElementById("qualityRecommendation");

    if (!checksContainer || !scoreElement || !bar || !recommendation) {
        return;
    }

    checksContainer.innerHTML = "";

    const checks = confidenceData?.checks || [];

    checks.forEach(check => {

        const item = document.createElement("div");
        item.className = "quality-item";

        let icon = "⚠️";
        let statusText = "Partial";

        if (check.status === "verified") {
            icon = "✅";
            statusText = "Verified";
        } else if (check.status === "unverified") {
            icon = "❌";
            statusText = "Unverified";
        }

        item.innerHTML = `
            <div class="quality-item-header">
                <span class="quality-item-name">
                    ${icon} ${check.name}
                </span>

                <span class="quality-status ${check.status}">
                    ${statusText}
                </span>
            </div>

            <div class="quality-item-message">
                ${check.message}
            </div>
        `;

        checksContainer.appendChild(item);
    });

    const score = Number(confidenceData?.score) || 0;

    scoreElement.textContent = `${score}%`;

    setTimeout(() => {
        bar.style.width = `${score}%`;
    }, 100);

    recommendation.innerHTML = `
        <strong>💡 Recommendation</strong><br>
        ${confidenceData?.recommendation || "No recommendation available."}
    `;
}
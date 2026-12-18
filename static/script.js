
// Get the HTML elements
const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const clearBtn = document.getElementById("clearBtn");
const backspaceBtn = document.getElementById("backspaceBtn");

const systemStatus = document.getElementById("systemStatus");
const statusDot = document.getElementById("statusDot");
const detectionStatus = document.getElementById("detectionStatus");

const morseOutput = document.getElementById("morseOutput");
const decodedOutput = document.getElementById("decodedOutput");

// Application state
let isActive = false;

let morseText = "";
let decodedText = "";

// Start detection interface

// Start detection
startBtn.addEventListener("click", async function () {

    try {
        const response = await fetch("/start", {
            method: "POST"
        });

        const data = await response.json();

        if (data.status === "success") {

            isActive = true;

            systemStatus.textContent = "System Active";
            detectionStatus.textContent = "ACTIVE";

            statusDot.classList.add("active");
            detectionStatus.classList.add("active");

            startBtn.disabled = true;
            stopBtn.disabled = false;
        }

    } catch (error) {
        console.error("Could not start detection:", error);
    }

});


// Stop detection
stopBtn.addEventListener("click", async function () {

    try {
        const response = await fetch("/stop", {
            method: "POST"
        });

        const data = await response.json();

        if (data.status === "success") {

            isActive = false;

            systemStatus.textContent = "System Offline";
            detectionStatus.textContent = "STANDBY";

            statusDot.classList.remove("active");
            detectionStatus.classList.remove("active");

            startBtn.disabled = false;
            stopBtn.disabled = true;
        }

    } catch (error) {
        console.error("Could not stop detection:", error);
    }

});


// Clear both outputs
clearBtn.addEventListener("click", function () {

    morseText = "";
    decodedText = "";

    morseOutput.textContent = "Your Morse code will appear here...";
    decodedOutput.textContent = "Your message will appear here...";

});

// Remove the last character from both outputs
backspaceBtn.addEventListener("click", function () {

    morseText = morseText.slice(0, -1);
    decodedText = decodedText.slice(0, -1);

    morseOutput.textContent =
        morseText || "Your Morse code will appear here...";

    decodedOutput.textContent =
        decodedText || "Your message will appear here...";

});

// Initial button state
stopBtn.disabled = true;

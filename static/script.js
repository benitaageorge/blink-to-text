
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
startBtn.addEventListener("click", function () {

    isActive = true;

    systemStatus.textContent = "Interface Active";
    detectionStatus.textContent = "ACTIVE";

    statusDot.classList.add("active");
    detectionStatus.classList.add("active");

    startBtn.disabled = true;
    stopBtn.disabled = false;

});

// Stop detection interface
stopBtn.addEventListener("click", function () {

    isActive = false;

    systemStatus.textContent = "System Offline";
    detectionStatus.textContent = "STANDBY";

    statusDot.classList.remove("active");
    detectionStatus.classList.remove("active");

    startBtn.disabled = false;
    stopBtn.disabled = true;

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

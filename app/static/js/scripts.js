function sendMessage() {
  const input = document.getElementById("messageInput");
  const message = input.value.trim();
  if (message) {
    const chatArea = document.getElementById("chatArea");
    const messageElement = document.createElement("div");
    messageElement.className = "message sent";
    messageElement.textContent = message;
    chatArea.appendChild(messageElement);
    input.value = "";
    chatArea.scrollTop = chatArea.scrollHeight;
  }
}

document
  .getElementById("messageInput")
  .addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
      sendMessage();
    }
  });

const llmsContainer = document.getElementById("llms");
const sliders = document.querySelector(".slidecontainer");

// Initialize sliders for the default value ('Custom') when the page loads
initializeSlidersWithDefaultValues();

// Event listener for the radio buttons
llmsContainer.addEventListener("change", function (event) {
  selectedSubpersonality = event.target.value;
  const subpersonalityShortRep = getSubpersonalityShortRep(
    selectedSubpersonality
  );

  if (subpersonalityShortRep) {
    fetchParams(subpersonalityShortRep);
    sliders.style.pointerEvents = "none";
    sliders.style.color = "#646669";
  } else {
    initializeSlidersWithDefaultValues();
    sliders.style.pointerEvents = "auto";
    sliders.style.color = "";
  }
});

//Sets the subpersonality in the form the backend expects
function getSubpersonalityShortRep(subpersonality) {
  const mapping = {
    "Crazy goth artist": "CGA",
    "Curious nerd": "CN",
    "Serious business lady": "SBL",
  };
  return mapping[subpersonality] || "";
}

//Sends a request to fetch slider values based on the selected subpersonality
function fetchParams(subpersonalityShortRep) {
  fetch("/get_params", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ subpersonality: subpersonalityShortRep }),
  })
    .then((response) =>
      response.ok
        ? response.json()
        : Promise.reject("Error fetching parameters")
    )
    .then((data) => updateSliders(data))
    .catch((error) => console.error("Error:", error));
}

// Initializes sliders to default values if custom subpersonality is selected
function initializeSlidersWithDefaultValues() {
  const defaultPsiTheory = {
    "Arousal level": 1,
    "Emotional valence": 1,
    "Goal directedness": 1,
    "Resolution level": 1,
    "Securing rate": 1,
    "Selection threshold": 1,
  };

  createSliders(sliders, defaultPsiTheory);
}

// creates the sliders and appends them to the container
function createSliders(container, params) {
  container.innerHTML = "";

  // Loop through each parameter to create a slider
  for (const [label, value] of Object.entries(params)) {
    const sliderId = label.toLowerCase().replace(/\s+/g, "-");

    container.innerHTML += `
      <div class="slider-group">
        <label for="${sliderId}">${label}</label>
        <input
          type="range"
          min="1"
          max="7"
          value="${value}"
          class="slider"
          id="${sliderId}"
        />
        <span class="slider-value" id="${sliderId}-value">${value}</span>
      </div>
    `;
  }

  document.querySelectorAll(".slider").forEach((slider) => {
    const valueDisplay = document.getElementById(`${slider.id}-value`);

    slider.addEventListener("input", function () {
      const min = slider.min;
      const max = slider.max;
      const value = slider.value;

      // Update the displayed value
      valueDisplay.textContent = value;

      // Calculate position based on slider value
      const percent = ((value - min) / (max - min)) * 100;
      valueDisplay.style.left = `calc(${percent}% - 10px)`; // Adjust -10px to center above the thumb

      // Update color based on slider thumb
      valueDisplay.style.color = "white"; // Change to the same color as the slider if needed
    });
  });
}

//Updates slider values based on data received from the backend
function updateSliders(data) {
  createSliders(sliders, data.psi_theory_slider_params);
  document.querySelectorAll("input[type='range']").forEach((slider) => {
    slider.style.setProperty("appearance", "none");
    slider.style.setProperty("webkit-appearance", "none");
    slider.style.setProperty("moz-appearance", "none");
    slider.style.setProperty("ms-appearance", "none");
    slider.style.background = "#363942";
    slider.style.borderRadius = "5px";
    slider.style.outline = "none";
  });
}

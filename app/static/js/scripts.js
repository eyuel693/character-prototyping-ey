const llmsContainer = document.getElementById("llms");
const sliders = document.querySelector(".slidecontainer");
const buttons = document.querySelectorAll(
  ".apply-button, .initialize-button, .send-button, .save-button, .restart-button, .force-button, .evaluate-button"
);
let selectedTheory = document.getElementById("theories").value;
let selectedSubpersonality = "";
let initialized = 0;

//function to disable all buttons and input elements
function disableElements() {
  document.getElementById("messageInput").disabled = true;
  document.getElementById("subpersonalities").disabled = true;
  document.getElementById("subpersonalities").style.cursor = "not-allowed";
  document.getElementById("theories").disabled = true;
  document.getElementById("theories").style.cursor = "not-allowed";
  document.getElementById("logFileName").disabled = true;
  document.getElementById("logFileName").style.cursor = "not-allowed";

  document.getElementsByName("llms").forEach((radio) => {
    radio.disabled = true;
    radio.style.cursor = "not-allowed";
  });

  sliders.classList.add("disabled-slider");

  buttons.forEach((button) => {
    button.disabled = true;
    button.style.cursor = "not-allowed";
  });
}

//function to enable all buttons and input elements
function enableElements() {
  document.getElementById("messageInput").disabled = false;
  document.getElementById("subpersonalities").disabled = false;
  document.getElementById("subpersonalities").style.cursor = "auto";
  document.getElementById("theories").disabled = false;
  document.getElementById("theories").style.cursor = "auto";
  document.getElementById("logFileName").disabled = false;
  document.getElementById("logFileName").style.cursor = "auto";

  document.getElementsByName("llms").forEach((radio) => {
    radio.disabled = false;
    radio.style.cursor = "auto";
  });

  sliders.classList.remove("disabled-slider");

  buttons.forEach((button) => {
    button.disabled = false;
    button.style.cursor = "pointer";
  });
}

// Function to update button visibility based on `initialized` value
function updateButtonVisibility() {
  if (initialized === 0) {
    document.querySelector(".initialize-button").style.display = "flex";
    document.querySelector(".force-button").style.display = "none";
  } else {
    document.querySelector(".initialize-button").style.display = "none";
    document.querySelector(".force-button").style.display = "flex";
  }
}

// Call the function to set the initial state
updateButtonVisibility();

function sendMessage() {
  const input = document.getElementById("messageInput");
  const sendBtn = document.querySelectorAll(".send-button");
  const message = input.value.trim();
  const sliders = document.querySelectorAll(".slider");
  const sliderValues = {};
  sliders.forEach((slider) => {
    sliderValues[slider.previousElementSibling.textContent] = slider.value;
  });

  if (message) {
    const chatArea = document.getElementById("chatArea");
    const messageElement = document.createElement("div");
    messageElement.className = "message sent";
    messageElement.textContent = message;
    chatArea.appendChild(messageElement);
    input.value = "";
    chatArea.scrollTop = chatArea.scrollHeight;

    // Create the spinner element dynamically
    const spinnerElement = document.createElement("div");
    spinnerElement.className = "chatSpinner";
    spinnerElement.id = "chatSpinner";
    spinnerElement.innerHTML = `
      <div class="dot"></div>
      <div class="dot"></div>
      <div class="dot"></div>
    `;
    chatArea.appendChild(spinnerElement);
    chatArea.scrollTop = chatArea.scrollHeight;

    input.disabled = true;
    sendBtn.disabled = true;

    const initData = {
      user_message: message,
      sliders: sliderValues,
    };

    // Disable all elements
    disableElements();

    // Send user message to the /chat route
    fetch("/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(initData),
    })
      .then((response) => response.json())
      .then((data) => {
        spinnerElement.style.display = "none";
        if (data.response) {
          const botMessageElement = document.createElement("div");
          botMessageElement.className = "message received";
          botMessageElement.innerHTML = data.response;
          chatArea.appendChild(botMessageElement);

          input.disabled = false;
          sendBtn.disabled = false;

          // Update rationale and expressions text fields
          document.getElementById("rationaleText").value = data.rationale;

          // Format expressions in a readable way
          const expressions = data.expressions;
          updateExpressionsTable(expressions);

          adjustTextareaHeight();

          chatArea.scrollTop = chatArea.scrollHeight;
        }
      })
      .catch((error) => {
        spinnerElement.style.display = "none";
        console.error("Error:", error);
      })
      .finally(() => {
        // Enable all elements
        enableElements();
      });
  }
}

document
  .getElementById("messageInput")
  .addEventListener("keypress", function (e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    } else if (e.key === "Enter" && e.shiftKey) {
      e.preventDefault();
      this.value += "\n";
    }
  });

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
    sliders.classList.add("disabled-slider");
  } else {
    initializeSlidersWithDefaultValues();
    sliders.classList.remove("disabled-slider");
  }
});

// Event listener for select theories
document.getElementById("theories").addEventListener("change", function () {
  selectedTheory = this.value;
  if (selectedSubpersonality) {
    const subpersonalityShortRep = getSubpersonalityShortRep(
      selectedSubpersonality
    );

    if (subpersonalityShortRep) {
      fetchParams(subpersonalityShortRep);
      return;
    }
  }

  initializeSlidersWithDefaultValues();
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
    "Arousal level": 4,
    "Emotional valence": 4,
    "Goal directedness": 4,
    "Resolution level": 4,
    "Securing rate": 4,
    "Selection threshold": 4,
  };
  const defaultFfm = {
    Agreeableness: 4,
    Conscientiousness: 4,
    Extraversion: 4,
    Neuroticism: 4,
    Openness: 4,
  };
  const defaultSpiralDynamics = {
    Absolutistic: 4,
    Egocentric: 4,
    Holistic: 4,
    Multiplistic: 4,
    Relativistic: 4,
    Survival: 4,
    Systemic: 4,
    Tribalistic: 4,
  };

  if (selectedTheory === "Dorners Psi Theory") {
    createSliders(sliders, defaultPsiTheory);
  } else if (selectedTheory === "Five Factor Model") {
    createSliders(sliders, defaultFfm);
  } else if (selectedTheory === "Spiral Dynamics") {
    createSliders(sliders, defaultSpiralDynamics);
  }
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
      valueDisplay.style.top = "35px";

      // Update color based on slider thumb
      valueDisplay.style.color = "white"; // Change to the same color as the slider if needed
    });
  });
}

//Updates slider values based on data received from the backend
function updateSliders(data) {
  if (selectedTheory === "Dorners Psi Theory") {
    createSliders(sliders, data.psi_theory_slider_params);
  } else if (selectedTheory === "Five Factor Model") {
    createSliders(sliders, data.ffm_slider_params);
  } else if (selectedTheory === "Spiral Dynamics") {
    createSliders(sliders, data.spiral_dynamics_slider_params);
  }
}

//Changes the slider values to the evaluated slider values
function updateSlidersWithEvaluatedValues(sliders, data) {
  for (const slider of sliders) {
    slider.value =
      data[
        slider.previousElementSibling.textContent
          .toLowerCase()
          .replace(/\s+/g, "_")
      ];
    const event = new Event("input", { bubbles: true });
    slider.dispatchEvent(event);
  }
}

// send data to initialize chat when the initialize button is clicked
document
  .querySelector(".initialize-button")
  .addEventListener("click", function () {
    const spinner = document.getElementById("spinner");
    const characterParams = document.getElementById("characterParams");
    const characterParamsBody = document.getElementById("characterParamsBody");

    // Show spinner and hide character params
    spinner.style.display = "inline-block";
    characterParams.style.display = "none";

    const selectedTheory = document.getElementById("theories").value;
    const selectedSubpersonality = document.querySelector(
      'input[name="llms"]:checked'
    ).value;
    const selectedLLM = document.getElementById("subpersonalities").value;

    const sliders = document.querySelectorAll(".slider");
    const sliderValues = {};
    sliders.forEach((slider) => {
      sliderValues[slider.previousElementSibling.textContent] = slider.value;
    });

    const data = {
      theory: selectedTheory,
      subpersonality: selectedSubpersonality,
      llm: selectedLLM,
      sliders: sliderValues,
    };

    // Disable all elements
    disableElements();

    fetch("/initialize", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.status === "success") {
          console.log("Chat initialized successfully:", data.character_state);
          // Populate character parameters
          characterParamsBody.innerHTML = "";
          for (const [param, value] of Object.entries(data.character_state)) {
            const row = document.createElement("tr");
            row.innerHTML = `<td>${param}</td><td>${value}</td>`;
            characterParamsBody.appendChild(row);
          }

          // Update initialized state and button visibility
          initialized = 1;
          updateButtonVisibility();
          // Show character params and success toast
          characterParams.style.display = "block";
          showToast("Chat initialized successfully!", "success");
        } else {
          console.error("Failed to initialize chat");
          showToast("Failed to initialize chat", "failure");
        }
      })
      .catch((error) => {
        console.error("Error:", error);
        showToast("Error initializing chat", "failure");
      })
      .finally(() => {
        // Hide spinner
        spinner.style.display = "none";
        // Enable all elements
        enableElements();
      });
  });

function showToast(message, type) {
  const toast = document.createElement("div");
  toast.className = "toast";
  toast.textContent = message;
  if (type === "success") {
    toast.classList.add("success");
  } else if (type === "failure") {
    toast.classList.add("failure");
  }
  document.body.appendChild(toast);
  toast.classList.add("show");
  setTimeout(() => {
    toast.classList.remove("show");
    document.body.removeChild(toast);
  }, 3000);
}

// Displays expressions in a table
function updateExpressionsTable(expressions) {
  if (!expressions || typeof expressions !== "object") {
    console.error("Invalid expressions object:", expressions);
    return;
  }

  const expressionsTableBody = document
    .getElementById("expressionsTable")
    .getElementsByTagName("tbody")[0];

  // Clear the existing rows
  expressionsTableBody.innerHTML = "";

  // Create a row for each expression
  for (const [key, value] of Object.entries(expressions)) {
    const row = document.createElement("tr");

    const keyCell = document.createElement("td");
    keyCell.textContent = key;

    const valueCell = document.createElement("td");
    valueCell.textContent = value;

    row.appendChild(keyCell);
    row.appendChild(valueCell);
    expressionsTableBody.appendChild(row);
  }
}

function adjustTextareaHeight() {
  const textarea = document.getElementById("rationaleText");
  textarea.style.height = "auto";
  textarea.style.height = `${textarea.scrollHeight}px`;

  const maxHeight = 200;
  if (textarea.scrollHeight > maxHeight) {
    textarea.style.height = `${maxHeight}px`;
  }
}

document
  .getElementById("restart-button")
  .addEventListener("click", function () {
    const chatArea = document.getElementById("chatArea");
    chatArea.innerHTML = "";
    chatArea.scrollTop = 0;

    document.getElementById("messageInput").value = "";
    document.getElementById("rationaleText").value = "";
    document
      .getElementById("expressionsTable")
      .getElementsByTagName("tbody")[0].innerHTML = "";
    document.getElementById("expressionsText").style.height = "100px";

    document.getElementById("messageInput").disabled = true;
    document.getElementById("messageInput").style.cursor = "not-allowed";
    document.querySelector(".send-button").disabled = true;
    document.querySelector(".send-button").style.cursor = "not-allowed";
    document.querySelector(".save-button").disabled = true;
    document.querySelector(".save-button").style.cursor = "not-allowed";
    document.querySelector(".restart-button").disabled = true;
    document.querySelector(".restart-button").style.cursor = "not-allowed";
    document.querySelector(".force-button").disabled = true;
    document.querySelector(".force-button").style.cursor = "not-allowed";
    document.querySelector(".evaluate-button").disabled = true;
    document.querySelector(".evaluate-button").style.cursor = "not-allowed";

    initialized = 0;
    updateButtonVisibility();

    showToast("Interface restarted successfully!", "success");
  });

document.querySelector(".save-button").addEventListener("click", function () {
  const spinner = document.createElement("div");
  spinner.className = "spinner";
  spinner.id = "saveSpinner";

  // Insert the spinner before the "Save" text
  this.insertBefore(spinner, this.firstChild);
  spinner.style.display = "inline-block";

  const logFileName = document.getElementById("logFileName").value;
  const selectedTheory = document.getElementById("theories").value;
  const selectedLLM = document.getElementById("subpersonalities").value;

  const data = {
    log_filename: logFileName,
    psychological_theory: selectedTheory,
    model: selectedLLM,
  };

  // Disable all elements
  disableElements();

  fetch("/save_logs", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.status === "success") {
        showToast("Logs saved successfully!", "success");
      } else {
        showToast("Failed to save logs", "failure");
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      showToast("Error saving logs", "failure");
    })
    .finally(() => {
      spinner.style.display = "none";
      // Enable all elements
      enableElements();
    });
});

document
  .querySelector(".evaluate-button")
  .addEventListener("click", function () {
    const characterParamsBody = document.getElementById("characterParamsBody");
    const spinner = document.createElement("div");
    spinner.className = "spinner";
    spinner.id = "saveSpinner";

    // Insert the spinner before the "Save" text
    this.insertBefore(spinner, this.firstChild);
    spinner.style.display = "inline-block";

    const selectedTheory = document.getElementById("theories").value;
    const selectedSubpersonality = document.querySelector(
      'input[name="llms"]:checked'
    ).value;
    //const selectedLLM = document.getElementById('subpersonalities').value;

    const sliders = document.querySelectorAll(".slider");
    const sliderValues = {};
    sliders.forEach((slider) => {
      sliderValues[slider.previousElementSibling.textContent] = slider.value;
    });

    const data = {
      theory: selectedTheory,
      subpersonality: selectedSubpersonality,
      sliders: sliderValues,
    };

    // Disable all elements
    disableElements();

    fetch("/evaluate_character", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    })
      .then((response) => response.json())
      .then((data) => {
        // console.log("data")
        if (data.status === "success") {
          console.log(data);
          // update sliders with evaluated values
          updateSlidersWithEvaluatedValues(sliders, data.params);

          // update character params
          characterParamsBody.innerHTML = "";
          for (const [param, value] of Object.entries(data.characters_params)) {
            const row = document.createElement("tr");
            row.innerHTML = `<td>${param}</td><td>${value}</td>`;
            characterParamsBody.appendChild(row);
          }

          // show rationale
          document.getElementById("rationaleText").value = data.rationale;

          showToast("Evaluation completed successfully!", "success");
        } else {
          console.error("Failed to complete evaluation");
          showToast("Failed to complete evaluation", "failure");
        }
      })
      .catch((error) => {
        console.error("Error:", error);
        showToast("Error completing evaluation", "failure");
      })
      .finally(() => {
        // Hide spinner
        spinner.style.display = "none";
        // Enable all elements
        enableElements();
      });
  });

// Send the currently selected theory to the backend when the page loads
fetch("/set_theory", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({ theory: selectedTheory }),
});

document.getElementById("theories").addEventListener("change", function () {
  selectedTheory = this.value;
  // Send the selected theory to the backend
  fetch("/set_theory", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ theory: selectedTheory }),
  });
});

// send data to force_parameters when the force parameters is clicked
document.querySelector(".force-button").addEventListener("click", function () {
  const characterParams = document.getElementById("characterParams");
  const characterParamsBody = document.getElementById("characterParamsBody");
  const forceSpinner = document.getElementById("forceSpinner");

  // Get the selected subpersonality
  const selectedSubpersonality = document.querySelector(
    'input[name="llms"]:checked'
  )?.value || "custom";  // Add fallback to "custom"

  const sliders = document.querySelectorAll(".slider");
  const sliderValues = {};
  sliders.forEach((slider) => {
    sliderValues[slider.previousElementSibling.textContent] = slider.value;
  });

  const data = {
    sliders: sliderValues,
    subpersonality: selectedSubpersonality  // Add this line
  };

  // Disable all elements
  disableElements();

  forceSpinner.style.display = "inline-block";

  fetch("/force_parameters", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.status === "success") {
        console.log(data.message, data.character_state);

        // Populate character parameters
        characterParamsBody.innerHTML = "";
        for (const [param, value] of Object.entries(data.character_state)) {
          const row = document.createElement("tr");
          row.innerHTML = `<td>${param}</td><td>${value}</td>`;
          characterParamsBody.appendChild(row);
        }

        // Show character params and success toast
        characterParams.style.display = "block";
        showToast(data.message, data.status);
      } else {
        console.error("Failed to update character parameters.");
        showToast(data.message, data.status);
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      showToast("Error applying force parameters", "failure");
    })
    .finally(() => {
      // Hide spinner
      forceSpinner.style.display = "none";
      // Enable all elements
      enableElements();
    });
});

// Event handler for the apply button
document.querySelector(".apply-button").addEventListener("click", function () {
  const selectedTheory = document.getElementById("theories").value;
  const applySpinner = document.getElementById("applySpinner");

  // Disable all elements
  disableElements();

  // Show spinner
  applySpinner.style.display = "inline-block";

  // Send the selected theory to the backend to apply
  fetch("/apply_theory", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ selected_theory: selectedTheory }),
  })
    .then((response) => response.json())
    .then((initializeData) => {
      if (initializeData.status === "success") {
        console.log(initializeData);

        // Call the initialize function
        const selectedSubpersonality = document.querySelector(
          'input[name="llms"]:checked'
        ).value;

        const sliders = document.querySelectorAll(".slider");
        const sliderValues = {};
        sliders.forEach((slider) => {
          sliderValues[slider.previousElementSibling.textContent] =
            slider.value;
        });

        const data = {
          theory: selectedTheory,
          subpersonality: selectedSubpersonality,
          llm: document.getElementById("subpersonalities").value,
          sliders: sliderValues,
        };

        return fetch("/initialize", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(data),
        });
      } else {
        throw new Error(initializeData.message || "Failed to apply theory");
      }
    })
    .then((response) => response.json())
    .then((data) => {
      if (data.status === "success") {
        console.log("Chat reinitialized successfully:", data.character_state);

        // Populate character parameters
        characterParamsBody.innerHTML = "";
        for (const [param, value] of Object.entries(data.character_state)) {
          const row = document.createElement("tr");
          row.innerHTML = `<td>${param}</td><td>${value}</td>`;
          characterParamsBody.appendChild(row);
        }

        // Show character params and success toast
        console.log("Theory applied successfully");
        showToast("Theory changed successfully!", "success");
        characterParams.style.display = "block";
      } else {
        throw new Error("Failed to reinitialize chat");
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      showToast(error.message || "Error processing request", "failure");
    })
    .finally(() => {
      // Always hide the spinner
      applySpinner.style.display = "none";
      // Enable all elements
      enableElements();
    });
});

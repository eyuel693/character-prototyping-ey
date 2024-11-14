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

document.getElementById("messageInput").addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
        sendMessage();
    }
});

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
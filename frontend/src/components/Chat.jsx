import React, { useState } from "react";
import axios from "axios";

const Chat = () => {
  const [userMessage, setUserMessage] = useState("");
  const [chatMessages, setChatMessages] = useState([]);
  const [sliders, setSliders] = useState({});

  const handleSendMessage = async () => {
    try {
      const response = await axios.post("/chat", {
        user_message: userMessage,
        sliders
      });

      setChatMessages((prevMessages) => [
        ...prevMessages,
        { role: "user", message: userMessage },
        { role: "system", message: response.data.response }
      ]);
      setUserMessage("");
    } catch (error) {
      console.error("Chat error", error);
    }
  };

  return (
    <div className="chat-container">
      <h2>Chat with Character</h2>
      <div>
        {chatMessages.map((msg, idx) => (
          <p key={idx}>
            <strong>{msg.role}:</strong> {msg.message}
          </p>
        ))}
      </div>

      <textarea
        value={userMessage}
        onChange={(e) => setUserMessage(e.target.value)}
        placeholder="Enter your message"
      />
      <button onClick={handleSendMessage}>Send</button>
    </div>
  );
};

export default Chat;

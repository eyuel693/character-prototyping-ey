import React, { useState, useEffect } from "react";
import axios from "axios";

import { useNavigate } from "react-router-dom";

const Dashboard = () => {
  const [theory, setTheory] = useState("Dorners Psi Theory");
  const [subpersonality, setSubpersonality] = useState("Crazy goth artist");
  const [llmModel, setLlmModel] = useState("OpenAI gpt-4o");
  const [sliders, setSliders] = useState({});
  const [loading, setLoading] = useState(false); // Loading state for Initialize button
  const navigate = useNavigate();

  useEffect(() => {
    // Fetch default slider values based on theory
    const defaultSliders = getDefaultSliders(theory);
    setSliders(defaultSliders);
  }, [theory]);

  const getDefaultSliders = (selectedTheory) => {
    switch (selectedTheory) {
      case "Dorners Psi Theory":
        return {
          "Arousal level": 4,
          "Emotional valence": 4,
          "Goal directedness": 4,
          "Resolution level": 4,
          "Securing rate": 4,
          "Selection threshold": 4,
        };
      case "Five Factor Model":
        return {
          Agreeableness: 4,
          Conscientiousness: 4,
          Extraversion: 4,
          Neuroticism: 4,
          Openness: 4,
        };
      case "Spiral Dynamics":
        return {
          Absolutistic: 4,
          Egocentric: 4,
          Holistic: 4,
          Multiplistic: 4,
          Relativistic: 4,
          Survival: 4,
          Systemic: 4,
          Tribalistic: 4,
        };
      default:
        return {};
    }
  };

  const handleInitialize = async () => {
    setLoading(true); // Start loading
    try {
      const response = await axios.post("/initialize", {
        theory,
        subpersonality,
        llm: llmModel,
        sliders,
      });

      if (response.data.status === "success") {
        alert("Initialization success!");
        navigate("/chat");
      } else {
        alert("Initialization failed.");
      }
    } catch (error) {
      console.error("Initialization error", error);
      alert("An error occurred during initialization.");
    } finally {
      setLoading(false); // Stop loading
    }
  };

  return (
    <div className="dashboard-container">
      <h2>Dashboard</h2>

      {/* Theory Selection */}
      <div>
        <label>Theory</label>
        <select value={theory} onChange={(e) => setTheory(e.target.value)}>
          <option>Dorners Psi Theory</option>
          <option>Five Factor Model</option>
          <option>Spiral Dynamics</option>
        </select>
      </div>

      {/* Subpersonality Selection */}
      <div>
        <label>Subpersonality</label>
        <select
          value={subpersonality}
          onChange={(e) => setSubpersonality(e.target.value)}
        >
          <option>Crazy goth artist</option>
          <option>Curious nerd</option>
          <option>Serious business lady</option>
        </select>
      </div>

      {/* LLM Model Selection */}
      <div>
        <label>LLM Model</label>
        <select value={llmModel} onChange={(e) => setLlmModel(e.target.value)}>
          <option>OpenAI gpt-4o</option>
          <option>OpenAI gpt-4-turbo</option>
          <option>OpenAI gpt-3.5-turbo</option>
        </select>
      </div>

      {/* Sliders */}
      <div>
        <h3>Sliders</h3>
        {Object.entries(sliders).map(([label, value]) => {
          const sliderId = label.toLowerCase().replace(/\s+/g, "-");
          return (
            <div key={label} className="slider-group">
              <label htmlFor={sliderId}>{label}</label>
              <input
                type="range"
                min="1"
                max="7"
                value={value}
                id={sliderId}
                onChange={(e) =>
                  setSliders((prev) => ({ ...prev, [label]: e.target.value }))
                }
              />
              <span className="slider-value" id={`${sliderId}-value`}>
                {value}
              </span>
            </div>
          );
        })}
      </div>

      {/* Initialize Button */}
      <button className="initialize-button" onClick={handleInitialize} disabled={loading}>
        {loading ? (
          <div className="spinner">
            <div className="dot"></div>
            <div className="dot"></div>
            <div className="dot"></div>
          </div>
        ) : (
          "Initialize"
        )}
      </button>
    </div>
  );
};

export default Dashboard;
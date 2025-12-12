import React, { useEffect, useState } from 'react';
import { fetchParams } from '../api';
import SliderParams from './SliderParams';

function Sidebar({
  psychologicalTheories,
  llmOptions,
  subpersonalities,
  selectedTheory,
  selectedLLM,
  selectedSubpersonality,
  sliders,
  onTheoryChange,
  onLLMChange,
  onSubpersonalityChange,
  onSliderChange,
  onInitializeChat,
  initialized,
}) {
  const [sliderParams, setSliderParams] = useState({});

  useEffect(() => {
    if (selectedSubpersonality) {
      fetchParams(selectedSubpersonality).then((data) => setSliderParams(data));
    }
  }, [selectedSubpersonality]);

  const handleSliderChange = (group, param, value) => {
    const updatedSliders = { ...sliders };
    if (!updatedSliders[group]) {
      updatedSliders[group] = {};
    }
    updatedSliders[group][param] = parseInt(value);
    onSliderChange(updatedSliders);
  };

  return (
    <div className="sidebar">
      <label>Select a Theory</label>
      <select value={selectedTheory} onChange={(e) => onTheoryChange(e.target.value)}>
        {psychologicalTheories.map((theory) => (
          <option key={theory} value={theory}>
            {theory}
          </option>
        ))}
      </select>

      <label>Select an LLM</label>
      <select value={selectedLLM} onChange={(e) => onLLMChange(e.target.value)}>
        {llmOptions.map((llm) => (
          <option key={llm} value={llm}>
            {llm}
          </option>
        ))}
      </select>

      <label>Select a Subpersonality</label>
      <select value={selectedSubpersonality} onChange={(e) => onSubpersonalityChange(e.target.value)}>
        {subpersonalities.map((personality) => (
          <option key={personality} value={personality}>
            {personality}
          </option>
        ))}
      </select>

      <div className="slidecontainer">
        <SliderParams params={sliderParams} onSliderChange={handleSliderChange} />
      </div>

      <button onClick={onInitializeChat} disabled={initialized}>
        {initialized ? 'Chat Initialized' : 'Initialize Chat'}
      </button>
    </div>
  );
}

export default Sidebar;
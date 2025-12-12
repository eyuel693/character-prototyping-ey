import React from 'react';

function SliderParams({ params, onSliderChange }) {
  const handleSliderChange = (group, param, value) => {
    onSliderChange(group, param, value);
  };

  return (
    <div className="slider-params">
      {Object.entries(params).map(([group, groupParams]) => (
        <div key={group} className="slider-group">
          <h4>{group}</h4>
          {Object.entries(groupParams).map(([param, value]) => (
            <div key={param} className="slider-item">
              <label>{param}: {value}</label>
              <input
                type="range"
                min="0"
                max="10"
                value={value}
                onChange={(e) => handleSliderChange(group, param, e.target.value)}
              />
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}

export default SliderParams;
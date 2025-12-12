import React from 'react';

function RightPanel({ expressions, rationale, logFileName, onLogFileNameChange, onSaveLogs }) {
  return (
    <div className="right-panel">
      <label>Log File Name</label>
      <input
        type="text"
        value={logFileName}
        onChange={(e) => onLogFileNameChange(e.target.value)}
        placeholder="Enter log file name"
      />
      <button onClick={onSaveLogs}>Save Logs</button>

      <label>Expressions</label>
      <table>
        <tbody>
          {Object.entries(expressions).map(([key, value]) => (
            <tr key={key}>
              <td>{key}</td>
              <td>{value}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <label>Rationale</label>
      <textarea value={rationale} readOnly />
    </div>
  );
}

export default RightPanel;
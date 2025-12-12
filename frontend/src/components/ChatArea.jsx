import React from 'react';

function ChatArea({ chatLog }) {
  return (
    <div className="chat-area">
      {chatLog.map((entry, index) => (
        <div key={index} className="message">
          <p><strong>User:</strong> {entry.user}</p>
          <p><strong>Bot:</strong> {entry.bot}</p>
        </div>
      ))}
    </div>
  );
}

export default ChatArea;
import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import ChatArea from './components/ChatArea';
import ChatInput from './components/ChatInput';
import RightPanel from './components/RightPanel';
import {
  fetchPsychologicalTheories,
  fetchLLMOptions,
  fetchSubpersonalities,
  initializeChat,
  sendMessage,
  saveLogs,
  evaluateCharacter,
  forceParameters,
  applyTheory,
} from './api';

function App() {
  const [psychologicalTheories, setPsychologicalTheories] = useState([]);
  const [llmOptions, setLlmOptions] = useState([]);
  const [subpersonalities, setSubpersonalities] = useState([]);
  const [selectedTheory, setSelectedTheory] = useState('');
  const [selectedLLM, setSelectedLLM] = useState('');
  const [selectedSubpersonality, setSelectedSubpersonality] = useState('');
  const [chatLog, setChatLog] = useState([]);
  const [sliders, setSliders] = useState({});
  const [expressions, setExpressions] = useState({});
  const [rationale, setRationale] = useState('');
  const [logFileName, setLogFileName] = useState('');
  const [initialized, setInitialized] = useState(false);

  // Fetch initial data on component mount
  useEffect(() => {
    fetchPsychologicalTheories().then((data) => setPsychologicalTheories(data));
    fetchLLMOptions().then((data) => setLlmOptions(data));
    fetchSubpersonalities().then((data) => setSubpersonalities(data));
  }, []);

  // Initialize chat session
  const handleInitializeChat = async () => {
    try {
      const result = await initializeChat(selectedTheory, selectedLLM, sliders, selectedSubpersonality);
      if (result.status === 'success') {
        setInitialized(true);
        alert('Chat initialized successfully!');
      }
    } catch (error) {
      console.error('Failed to initialize chat:', error);
      alert('Failed to initialize chat.');
    }
  };

  // Send user message and receive bot response
  const handleSendMessage = async (message) => {
    try {
      const response = await sendMessage(message, sliders);
      setChatLog([...chatLog, { user: message, bot: response.response }]);
      setRationale(response.rationale);
      setExpressions(response.expressions);
    } catch (error) {
      console.error('Failed to send message:', error);
      alert('Failed to send message.');
    }
  };

  // Save interaction logs to Google Drive
  const handleSaveLogs = async () => {
    try {
      const result = await saveLogs(logFileName, selectedLLM, selectedTheory);
      if (result.status === 'success') {
        alert('Logs saved successfully!');
      }
    } catch (error) {
      console.error('Failed to save logs:', error);
      alert('Failed to save logs.');
    }
  };

  // Evaluate character parameters
  const handleEvaluateCharacter = async () => {
    try {
      const result = await evaluateCharacter(selectedTheory, sliders, selectedSubpersonality);
      if (result.status === 'success') {
        setSliders(result.params);
        setRationale(result.rationale);
        alert('Evaluation completed successfully!');
      }
    } catch (error) {
      console.error('Failed to evaluate character:', error);
      alert('Failed to evaluate character.');
    }
  };

  // Force update character parameters
  const handleForceParameters = async () => {
    try {
      const result = await forceParameters(sliders, selectedSubpersonality);
      if (result.status === 'success') {
        alert('Character parameters updated successfully!');
      }
    } catch (error) {
      console.error('Failed to force parameters:', error);
      alert('Failed to force parameters.');
    }
  };

  // Apply psychological theory
  const handleApplyTheory = async () => {
    try {
      const result = await applyTheory(selectedTheory);
      if (result.status === 'success') {
        alert('Psychological theory applied successfully!');
      }
    } catch (error) {
      console.error('Failed to apply theory:', error);
      alert('Failed to apply theory.');
    }
  };

  return (
    <div className="container">
      {/* Sidebar */}
      <Sidebar
        psychologicalTheories={psychologicalTheories}
        llmOptions={llmOptions}
        subpersonalities={subpersonalities}
        selectedTheory={selectedTheory}
        selectedLLM={selectedLLM}
        selectedSubpersonality={selectedSubpersonality}
        sliders={sliders}
        onTheoryChange={setSelectedTheory}
        onLLMChange={setSelectedLLM}
        onSubpersonalityChange={setSelectedSubpersonality}
        onSliderChange={setSliders}
        onInitializeChat={handleInitializeChat}
        onForceParameters={handleForceParameters}
        onApplyTheory={handleApplyTheory}
        initialized={initialized}
      />

      {/* Main Chat Area */}
      <div className="main-content">
        <ChatArea chatLog={chatLog} />
        <ChatInput onSendMessage={handleSendMessage} />
      </div>

      {/* Right Panel */}
      <RightPanel
        expressions={expressions}
        rationale={rationale}
        logFileName={logFileName}
        onLogFileNameChange={setLogFileName}
        onSaveLogs={handleSaveLogs}
        onEvaluateCharacter={handleEvaluateCharacter}
      />
    </div>
  );
}

export default App;
const BASE_URL = 'http://127.0.0.1:5000';

/**
 * Fetches psychological theories from the backend.
 * @returns {Promise<Array>} List of psychological theories.
 */
export const fetchPsychologicalTheories = async () => {
  try {
    const response = await fetch(`${BASE_URL}/`);
    if (!response.ok) throw new Error('Failed to fetch psychological theories');
    const data = await response.json();
    return data.psychological_theories;
  } catch (error) {
    console.error('Error fetching psychological theories:', error);
    throw error;
  }
};

/**
 * Fetches LLM options from the backend.
 * @returns {Promise<Array>} List of LLM options.
 */
export const fetchLLMOptions = async () => {
  try {
    const response = await fetch(`${BASE_URL}/`);
    if (!response.ok) throw new Error('Failed to fetch LLM options');
    const data = await response.json();
    return data.llm_options;
  } catch (error) {
    console.error('Error fetching LLM options:', error);
    throw error;
  }
};

/**
 * Fetches subpersonality options from the backend.
 * @returns {Promise<Array>} List of subpersonality options.
 */
export const fetchSubpersonalities = async () => {
  try {
    const response = await fetch(`${BASE_URL}/`);
    if (!response.ok) throw new Error('Failed to fetch subpersonalities');
    const data = await response.json();
    return data.subpersonality_options;
  } catch (error) {
    console.error('Error fetching subpersonalities:', error);
    throw error;
  }
};

/**
 * Fetches slider parameters for a given subpersonality.
 * @param {string} subpersonality - Selected subpersonality.
 * @returns {Promise<Object>} Slider parameters for the subpersonality.
 */
export const fetchParams = async (subpersonality) => {
  try {
    const response = await fetch(`${BASE_URL}/get_params`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ subpersonality }),
    });
    if (!response.ok) throw new Error('Failed to fetch parameters');
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error fetching parameters:', error);
    throw error;
  }
};

/**
 * Initializes the chat session with selected theory, LLM, sliders, and subpersonality.
 * @param {string} theory - Selected psychological theory.
 * @param {string} llm - Selected LLM model.
 * @param {Object} sliders - Slider parameter values.
 * @param {string} subpersonality - Selected subpersonality.
 * @returns {Promise<Object>} Initialization response.
 */
export const initializeChat = async (theory, llm, sliders, subpersonality) => {
  try {
    const response = await fetch(`${BASE_URL}/initialize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ theory, llm, sliders, subpersonality }),
    });
    if (!response.ok) throw new Error('Failed to initialize chat');
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error initializing chat:', error);
    throw error;
  }
};

/**
 * Sends a message to the chatbot and retrieves the response.
 * @param {string} message - User's message.
 * @param {Object} sliders - Current slider parameter values.
 * @returns {Promise<Object>} Chatbot response.
 */
export const sendMessage = async (message, sliders) => {
  try {
    const response = await fetch(`${BASE_URL}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_message: message, sliders }),
    });
    if (!response.ok) throw new Error('Failed to send message');
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error sending message:', error);
    throw error;
  }
};

/**
 * Saves interaction logs to Google Drive via the backend.
 * @param {string} logFileName - Name of the log file.
 * @param {string} model - Selected LLM model.
 * @param {string} psychologicalTheory - Selected psychological theory.
 * @returns {Promise<Object>} Save logs response.
 */
export const saveLogs = async (logFileName, model, psychologicalTheory) => {
  try {
    const response = await fetch(`${BASE_URL}/save_logs`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ log_filename: logFileName, model, psychological_theory: psychologicalTheory }),
    });
    if (!response.ok) throw new Error('Failed to save logs');
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error saving logs:', error);
    throw error;
  }
};

/**
 * Evaluates the character based on the selected theory.
 * @param {string} theory - Selected psychological theory.
 * @param {Object} sliders - Current slider parameter values.
 * @param {string} subpersonality - Selected subpersonality.
 * @returns {Promise<Object>} Evaluation response.
 */
export const evaluateCharacter = async (theory, sliders, subpersonality) => {
  try {
    const response = await fetch(`${BASE_URL}/evaluate_character`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ theory, sliders, subpersonality }),
    });
    if (!response.ok) throw new Error('Failed to evaluate character');
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error evaluating character:', error);
    throw error;
  }
};

/**
 * Applies a new psychological theory to the chat session.
 * @param {string} selectedTheory - New psychological theory.
 * @returns {Promise<Object>} Theory application response.
 */
export const applyTheory = async (selectedTheory) => {
  try {
    const response = await fetch(`${BASE_URL}/apply_theory`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ selected_theory: selectedTheory }),
    });
    if (!response.ok) throw new Error('Failed to apply theory');
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error applying theory:', error);
    throw error;
  }
};

/**
 * Updates character parameters with specified values.
 * @param {Object} sliders - New slider parameter values.
 * @param {string} subpersonality - Selected subpersonality.
 * @returns {Promise<Object>} Parameter update response.
 */
export const forceParameters = async (sliders, subpersonality) => {
  try {
    const response = await fetch(`${BASE_URL}/force_parameters`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sliders, subpersonality }),
    });
    if (!response.ok) throw new Error('Failed to update parameters');
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error updating parameters:', error);
    throw error;
  }
};

/**
 * Checks if a log file exists in Google Drive.
 * @param {string} folderName - Folder name in Google Drive.
 * @param {string} logFileName - Log file name.
 * @returns {Promise<Object>} Log existence response.
 */
export const checkSavedLogs = async (folderName, logFileName) => {
  try {
    const response = await fetch(`${BASE_URL}/check_saved_logs`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ folder_name: folderName, log_filename: logFileName }),
    });
    if (!response.ok) throw new Error('Failed to check logs');
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error checking logs:', error);
    throw error;
  }
};
/**
 * Custom hook for chat functionality
 */

import { useState } from 'react';
import { chat as chatAPI } from '../services/api';

export const useChat = () => {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [sources, setSources] = useState([]);

  const sendMessage = async (message, filters = null) => {
    setLoading(true);
    setError(null);

    // Add user message to chat
    const userMessage = { role: 'user', content: message };
    setMessages(prev => [...prev, userMessage]);

    try {
      // Prepare conversation history for API
      const history = messages.map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      // Call API
      const response = await chatAPI(message, history, filters);

      // Add assistant response to chat
      const assistantMessage = {
        role: 'assistant',
        content: response.response
      };

      setMessages(prev => [...prev, assistantMessage]);
      setSources(response.sources);

      setLoading(false);
      return response;

    } catch (err) {
      setError(err.message || 'Failed to send message');
      setLoading(false);
      throw err;
    }
  };

  const clearConversation = () => {
    setMessages([]);
    setSources([]);
    setError(null);
  };

  return {
    messages,
    loading,
    error,
    sources,
    sendMessage,
    clearConversation
  };
};

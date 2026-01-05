/**
 * Chat Interface Component
 */

import { useState, useRef, useEffect } from 'react';
import { useChat } from '../hooks/useChat';
import { EmailCard } from './EmailCard';

export const ChatInterface = ({ filters, onEmailClick }) => {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);
  const { messages, loading, error, sources, sendMessage, clearConversation } = useChat();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!input.trim() || loading) return;

    const message = input.trim();
    setInput('');

    try {
      await sendMessage(message, filters);
    } catch (err) {
      console.error('Chat error:', err);
    }
  };

  return (
    <div className="flex flex-col h-full bg-white rounded-lg shadow-lg">
      {/* Header */}
      <div className="bg-blue-50 px-6 py-4 border-b flex justify-between items-center">
        <div>
          <h2 className="text-xl font-semibold text-gray-900">Email Assistant</h2>
          <p className="text-sm text-gray-600">Ask questions about your emails</p>
        </div>
        {messages.length > 0 && (
          <button
            onClick={clearConversation}
            className="text-sm text-blue-600 hover:text-blue-800 underline"
          >
            Clear Conversation
          </button>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 py-12">
            <p className="text-lg mb-2">Start a conversation!</p>
            <p className="text-sm">Try asking:</p>
            <ul className="mt-4 space-y-2 text-left inline-block">
              <li className="text-blue-600">"What emails did I receive about the project?"</li>
              <li className="text-blue-600">"Tell me about upcoming meetings"</li>
              <li className="text-blue-600">"Summarize emails from john@example.com"</li>
            </ul>
          </div>
        )}

        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-lg px-4 py-3 ${
                msg.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-900'
              }`}
            >
              <p className="whitespace-pre-wrap">{msg.content}</p>
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 rounded-lg px-4 py-3">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              </div>
            </div>
          </div>
        )}

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Sources */}
      {sources.length > 0 && (
        <div className="border-t bg-gray-50 px-6 py-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">
            Source Emails ({sources.length})
          </h3>
          <div className="grid grid-cols-1 gap-2 max-h-40 overflow-y-auto">
            {sources.map((source, idx) => (
              <div
                key={idx}
                onClick={() => onEmailClick({ email_id: source.email_id, ...source })}
                className="text-sm p-2 bg-white border rounded cursor-pointer hover:bg-blue-50 transition-colors"
              >
                <div className="font-medium text-gray-900">{source.subject}</div>
                <div className="text-gray-600 text-xs">{source.sender}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <div className="border-t p-4">
        <form onSubmit={handleSubmit} className="flex space-x-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about your emails..."
            disabled={loading}
            className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors font-medium"
          >
            Send
          </button>
        </form>
      </div>
    </div>
  );
};

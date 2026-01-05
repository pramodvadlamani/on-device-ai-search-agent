/**
 * Email Modal Component - Display full email content
 */

import { useState, useEffect } from 'react';
import { getEmailById } from '../services/api';

export const EmailModal = ({ emailId, onClose }) => {
  const [email, setEmail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchEmail = async () => {
      try {
        setLoading(true);
        const data = await getEmailById(emailId);
        setEmail(data);
      } catch (err) {
        setError(err.message || 'Failed to load email');
      } finally {
        setLoading(false);
      }
    };

    if (emailId) {
      fetchEmail();
    }
  }, [emailId]);

  const formatDate = (dateStr) => {
    if (!dateStr) return 'N/A';
    try {
      return new Date(dateStr).toLocaleString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch {
      return dateStr;
    }
  };

  if (!emailId) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden">
        {/* Header */}
        <div className="bg-gray-100 px-6 py-4 border-b flex justify-between items-center">
          <h2 className="text-xl font-semibold text-gray-900">Email Details</h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700 text-2xl leading-none"
          >
            ×
          </button>
        </div>

        {/* Content */}
        <div className="overflow-y-auto max-h-[calc(90vh-80px)] p-6">
          {loading && (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              <p className="mt-2 text-gray-600">Loading email...</p>
            </div>
          )}

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
              {error}
            </div>
          )}

          {email && (
            <div className="space-y-4">
              {/* Subject */}
              <div>
                <h3 className="text-2xl font-bold text-gray-900 mb-4">
                  {email.subject || '(No Subject)'}
                </h3>
              </div>

              {/* Metadata */}
              <div className="bg-gray-50 rounded-lg p-4 space-y-2">
                <div className="grid grid-cols-[100px_1fr] gap-2">
                  <span className="font-semibold text-gray-700">From:</span>
                  <span className="text-gray-900">{email.sender}</span>

                  <span className="font-semibold text-gray-700">To:</span>
                  <span className="text-gray-900">{email.recipients.join(', ')}</span>

                  {email.cc && email.cc.length > 0 && (
                    <>
                      <span className="font-semibold text-gray-700">CC:</span>
                      <span className="text-gray-900">{email.cc.join(', ')}</span>
                    </>
                  )}

                  <span className="font-semibold text-gray-700">Date:</span>
                  <span className="text-gray-900">{formatDate(email.date)}</span>

                  {email.attachments && email.attachments.length > 0 && (
                    <>
                      <span className="font-semibold text-gray-700">Attachments:</span>
                      <div className="flex flex-wrap gap-2">
                        {email.attachments.map((att, idx) => (
                          <span
                            key={idx}
                            className="inline-flex items-center px-2 py-1 bg-blue-100 text-blue-800 rounded text-sm"
                          >
                            📎 {att.name}
                          </span>
                        ))}
                      </div>
                    </>
                  )}
                </div>
              </div>

              {/* Body */}
              <div className="border-t pt-4">
                <h4 className="font-semibold text-gray-700 mb-2">Message:</h4>
                <div className="bg-white border rounded-lg p-4">
                  <pre className="whitespace-pre-wrap font-sans text-gray-900">
                    {email.body}
                  </pre>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="bg-gray-100 px-6 py-4 border-t flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

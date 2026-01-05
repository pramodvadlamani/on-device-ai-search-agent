/**
 * Email Card Component - Display email snippet in results
 */

export const EmailCard = ({ email, onClick }) => {
  const formatDate = (dateStr) => {
    if (!dateStr) return 'N/A';
    try {
      return new Date(dateStr).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      });
    } catch {
      return dateStr;
    }
  };

  return (
    <div
      className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer"
      onClick={() => onClick && onClick(email)}
    >
      <div className="flex justify-between items-start mb-2">
        <h3 className="text-lg font-semibold text-gray-900 flex-1">
          {email.subject || '(No Subject)'}
        </h3>
        {email.has_attachments && (
          <span className="text-gray-500 ml-2">📎</span>
        )}
      </div>

      <div className="text-sm text-gray-600 mb-2">
        <span className="font-medium">From:</span> {email.sender}
        <span className="mx-2">•</span>
        <span>{formatDate(email.date)}</span>
      </div>

      <p className="text-gray-700 text-sm line-clamp-3">
        {email.snippet}
      </p>

      {email.score && (
        <div className="mt-2 text-xs text-gray-500">
          Relevance: {(email.score * 100).toFixed(0)}%
        </div>
      )}
    </div>
  );
};

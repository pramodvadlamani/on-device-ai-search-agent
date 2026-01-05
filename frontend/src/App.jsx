/**
 * Main App Component
 */

import { useState } from 'react';
import { Header } from './components/Header';
import { SearchBar } from './components/SearchBar';
import { FilterSidebar } from './components/FilterSidebar';
import { ChatInterface } from './components/ChatInterface';
import { EmailCard } from './components/EmailCard';
import { EmailModal } from './components/EmailModal';
import { useSearch } from './hooks/useSearch';

function App() {
  const [activeTab, setActiveTab] = useState('chat'); // 'search' or 'chat'
  const [filters, setFilters] = useState(null);
  const [selectedEmailId, setSelectedEmailId] = useState(null);

  const { results, loading, error, search, clearResults } = useSearch();

  const handleSearch = async (query) => {
    await search(query, filters);
  };

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
  };

  const handleClearFilters = () => {
    setFilters(null);
    clearResults();
  };

  const handleEmailClick = (email) => {
    setSelectedEmailId(email.email_id);
  };

  const closeEmailModal = () => {
    setSelectedEmailId(null);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />

      <div className="container mx-auto px-4 py-6">
        {/* Tab Navigation */}
        <div className="flex space-x-1 mb-6 bg-white rounded-lg p-1 shadow-sm">
          <button
            onClick={() => setActiveTab('chat')}
            className={`flex-1 py-3 px-4 rounded-md font-medium transition-colors ${
              activeTab === 'chat'
                ? 'bg-blue-600 text-white'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            💬 Chat Assistant
          </button>
          <button
            onClick={() => setActiveTab('search')}
            className={`flex-1 py-3 px-4 rounded-md font-medium transition-colors ${
              activeTab === 'search'
                ? 'bg-blue-600 text-white'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            🔍 Search
          </button>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Sidebar - Filters */}
          <div className="lg:col-span-1">
            <FilterSidebar
              onFilterChange={handleFilterChange}
              onClear={handleClearFilters}
            />

            {filters && (
              <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                <p className="text-sm font-medium text-blue-900">Filters Active</p>
                <p className="text-xs text-blue-700 mt-1">
                  {Object.keys(filters).length} filter(s) applied
                </p>
              </div>
            )}
          </div>

          {/* Main Content Area */}
          <div className="lg:col-span-3">
            {activeTab === 'chat' && (
              <div className="h-[calc(100vh-280px)]">
                <ChatInterface
                  filters={filters}
                  onEmailClick={handleEmailClick}
                />
              </div>
            )}

            {activeTab === 'search' && (
              <div>
                {/* Search Bar */}
                <div className="mb-6">
                  <SearchBar onSearch={handleSearch} loading={loading} />
                </div>

                {/* Error Message */}
                {error && (
                  <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
                    {error}
                  </div>
                )}

                {/* Search Results */}
                {loading && (
                  <div className="text-center py-12">
                    <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
                    <p className="mt-4 text-gray-600">Searching emails...</p>
                  </div>
                )}

                {!loading && results.length > 0 && (
                  <div>
                    <div className="mb-4 text-sm text-gray-600">
                      Found {results.length} result{results.length !== 1 ? 's' : ''}
                    </div>
                    <div className="space-y-4">
                      {results.map((email) => (
                        <EmailCard
                          key={email.email_id}
                          email={email}
                          onClick={handleEmailClick}
                        />
                      ))}
                    </div>
                  </div>
                )}

                {!loading && !error && results.length === 0 && (
                  <div className="text-center py-12 text-gray-500">
                    <p className="text-lg">No emails found</p>
                    <p className="text-sm mt-2">Try a different search query</p>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Email Modal */}
      {selectedEmailId && (
        <EmailModal
          emailId={selectedEmailId}
          onClose={closeEmailModal}
        />
      )}
    </div>
  );
}

export default App;

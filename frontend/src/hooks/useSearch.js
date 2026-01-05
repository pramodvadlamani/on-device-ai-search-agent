/**
 * Custom hook for search functionality
 */

import { useState } from 'react';
import { searchEmails } from '../services/api';

export const useSearch = () => {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const search = async (query, filters = null, topK = 10) => {
    if (!query || query.trim() === '') {
      setResults([]);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await searchEmails(query, filters, topK);
      setResults(response.results || []);
      setLoading(false);
      return response;

    } catch (err) {
      setError(err.message || 'Search failed');
      setLoading(false);
      throw err;
    }
  };

  const clearResults = () => {
    setResults([]);
    setError(null);
  };

  return {
    results,
    loading,
    error,
    search,
    clearResults
  };
};

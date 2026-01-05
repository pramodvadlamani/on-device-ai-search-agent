/**
 * Filter Sidebar Component
 */

import { useState } from 'react';

export const FilterSidebar = ({ onFilterChange, onClear }) => {
  const [filters, setFilters] = useState({
    sender: '',
    recipient: '',
    date_from: '',
    date_to: '',
    has_attachments: null
  });

  const handleChange = (field, value) => {
    const newFilters = {
      ...filters,
      [field]: value
    };
    setFilters(newFilters);

    // Clean up empty values
    const cleanFilters = Object.entries(newFilters).reduce((acc, [key, val]) => {
      if (val !== '' && val !== null) {
        acc[key] = val;
      }
      return acc;
    }, {});

    onFilterChange(Object.keys(cleanFilters).length > 0 ? cleanFilters : null);
  };

  const handleClear = () => {
    const emptyFilters = {
      sender: '',
      recipient: '',
      date_from: '',
      date_to: '',
      has_attachments: null
    };
    setFilters(emptyFilters);
    onClear();
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-semibold text-gray-900">Filters</h3>
        <button
          onClick={handleClear}
          className="text-sm text-blue-600 hover:text-blue-800"
        >
          Clear All
        </button>
      </div>

      <div className="space-y-4">
        {/* Sender Filter */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Sender
          </label>
          <input
            type="email"
            value={filters.sender}
            onChange={(e) => handleChange('sender', e.target.value)}
            placeholder="john@example.com"
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Recipient Filter */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Recipient
          </label>
          <input
            type="email"
            value={filters.recipient}
            onChange={(e) => handleChange('recipient', e.target.value)}
            placeholder="jane@example.com"
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Date Range */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            From Date
          </label>
          <input
            type="date"
            value={filters.date_from}
            onChange={(e) => handleChange('date_from', e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            To Date
          </label>
          <input
            type="date"
            value={filters.date_to}
            onChange={(e) => handleChange('date_to', e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Attachments Filter */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Attachments
          </label>
          <div className="space-y-2">
            <label className="flex items-center">
              <input
                type="radio"
                name="attachments"
                checked={filters.has_attachments === null}
                onChange={() => handleChange('has_attachments', null)}
                className="mr-2"
              />
              <span className="text-sm text-gray-700">All</span>
            </label>
            <label className="flex items-center">
              <input
                type="radio"
                name="attachments"
                checked={filters.has_attachments === true}
                onChange={() => handleChange('has_attachments', true)}
                className="mr-2"
              />
              <span className="text-sm text-gray-700">With attachments</span>
            </label>
            <label className="flex items-center">
              <input
                type="radio"
                name="attachments"
                checked={filters.has_attachments === false}
                onChange={() => handleChange('has_attachments', false)}
                className="mr-2"
              />
              <span className="text-sm text-gray-700">Without attachments</span>
            </label>
          </div>
        </div>
      </div>
    </div>
  );
};

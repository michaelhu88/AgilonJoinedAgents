import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';
import ERPPlanDisplay from './components/ERPPlanDisplay';
import ChatInterface from './components/ChatInterface';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [loading, setLoading] = useState(false);
  const [plan, setPlan] = useState(null);
  const [error, setError] = useState(null);
  const [industries, setIndustries] = useState({});
  const [loadingIndustries, setLoadingIndustries] = useState(true);

  // Load industries from API on mount
  useEffect(() => {
    const fetchIndustries = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/industry-list`);
        setIndustries(response.data);
      } catch (err) {
        console.error('Error loading industries:', err);
        // Fallback to empty if API fails
        setIndustries({});
      } finally {
        setLoadingIndustries(false);
      }
    };

    fetchIndustries();
  }, []);

  const handlePlanGeneration = async (businessData, confirmedModules = null) => {
    setLoading(true);
    setError(null);
    setPlan(null);

    try {
      const requestBody = {
        business_profile: businessData
      };

      if (confirmedModules) {
        requestBody.confirmed_modules = confirmedModules;
      }

      const response = await axios.post(`${API_BASE_URL}/api/plan`, requestBody);

      if (response.data.success) {
        setPlan(response.data.plan);
      } else {
        setError(response.data.error || 'Failed to generate plan');
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = (backToModules = false) => {
    setPlan(null);
    setError(null);

    // If we want to go back to module refinement, trigger a callback
    if (backToModules && window.resetToModuleConfirmation) {
      window.resetToModuleConfirmation();
    }
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>🏢 Modular ERP Planning Agent</h1>
        <p className="subtitle">AI-Powered ERP Module Selection & Implementation Planning</p>
      </header>

      <main className="app-main">
        {/* Keep ChatInterface mounted but hidden to preserve state */}
        <div style={{ display: !plan && !loading && !loadingIndustries ? 'flex' : 'none', width: '100%', justifyContent: 'center', alignItems: 'center' }}>
          <ChatInterface
            onPlanGenerated={handlePlanGeneration}
            industries={industries}
          />
        </div>

        {loadingIndustries && (
          <div className="loading-container">
            <div className="loading-spinner"></div>
            <p>Loading industries...</p>
          </div>
        )}

        {loading && (
          <div className="loading-container">
            <div className="loading-spinner"></div>
            <p>Generating your customized ERP plan...</p>
            <p className="loading-subtext">This may take 10-30 seconds</p>
          </div>
        )}

        {error && !loading && (
          <div className="error-container">
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
            <button onClick={handleReset} className="reset-button">
              Try Again
            </button>
          </div>
        )}

        {plan && (
          <ERPPlanDisplay plan={plan} onReset={handleReset} />
        )}
      </main>

      <footer className="app-footer">
        <p>Powered by AI (Google Gemini) • Built with React & FastAPI</p>
      </footer>
    </div>
  );
}

export default App;

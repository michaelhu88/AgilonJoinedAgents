import React, { useState } from 'react';
import './ERPPlanDisplay.css';

const ERPPlanDisplay = ({ plan, onReset }) => {
  const [expandedModule, setExpandedModule] = useState(null);

  const getPriorityColor = (priority) => {
    const colors = {
      critical: '#dc2626',
      high: '#ea580c',
      medium: '#ca8a04',
      low: '#16a34a'
    };
    return colors[priority] || '#6b7280';
  };

  const getPriorityEmoji = (priority) => {
    const emojis = {
      critical: '🔴',
      high: '🟠',
      medium: '🟡',
      low: '🟢'
    };
    return emojis[priority] || '⚪';
  };

  const getCategoryEmoji = (category) => {
    const emojis = {
      Finance: '💰',
      'Human Resources': '👥',
      'Supply Chain': '📦',
      Manufacturing: '🏭',
      Sales: '💼',
      'Project Management': '📊',
      'E-commerce': '🛒',
      Analytics: '📈',
      Compliance: '✅',
      Healthcare: '🏥',
      Retail: '🏪'
    };
    return emojis[category] || '📋';
  };

  // Group modules by implementation phase
  const modulesByPhase = {};
  plan.recommended_modules.forEach(rec => {
    if (!modulesByPhase[rec.implementation_phase]) {
      modulesByPhase[rec.implementation_phase] = [];
    }
    modulesByPhase[rec.implementation_phase].push(rec);
  });

  // Sort modules within each phase by priority
  const priorityOrder = { critical: 0, high: 1, medium: 2, low: 3 };
  Object.keys(modulesByPhase).forEach(phase => {
    modulesByPhase[phase].sort((a, b) =>
      priorityOrder[a.priority] - priorityOrder[b.priority]
    );
  });

  const handleAccept = async () => {
    try {
      // Prepare data for CodingAgent
      const erpPlanData = {
        // Fields expected by CodingAgent for project creation
        title: `ERP Implementation for ${plan.business_profile.company_name}`,
        summary: plan.business_profile.business_description,
        stack: ["React", "TypeScript", "Tailwind CSS", "Vite"],
        features: plan.recommended_modules.map(rec => rec.module.name),

        // Full plan for reference
        fullPlan: plan,

        // Auto-clone configuration
        autoClone: true,
        repoUrl: "https://github.com/michaelhu88/base-m1-v1.git"
      };

      // Use URL params to pass data (localStorage doesn't work across different origins/ports)
      const encodedData = btoa(encodeURIComponent(JSON.stringify(erpPlanData)));

      // Navigate to CodingAgent on port 3001
      window.location.href = `http://localhost:3001?planData=${encodedData}`;
    } catch (error) {
      alert(`Error preparing plan data: ${error.message}`);
    }
  };

  const handleDecline = () => {
    // Confirm before declining
    if (window.confirm('Are you sure you want to decline this plan and refine the modules?')) {
      onReset(true); // Pass true to go back to module confirmation
    }
  };

  return (
    <div className="plan-display">
      <div className="plan-header">
        <div>
          <h2>🎯 ERP Implementation Plan</h2>
          <h3>{plan.business_profile.company_name}</h3>
          <p className="industry-tag">
            {plan.business_profile.industry.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())} •
            {' '}{plan.business_profile.company_size.charAt(0).toUpperCase() + plan.business_profile.company_size.slice(1)} Company
          </p>
        </div>
        <div className="plan-actions">
          <button onClick={handleAccept} className="accept-button">
            ✅ Accept Plan
          </button>
          <button onClick={handleDecline} className="decline-button">
            ❌ Decline Plan
          </button>
        </div>
      </div>

      <div className="plan-summary">
        <div className="summary-card">
          <div className="summary-number">{plan.total_modules}</div>
          <div className="summary-label">Modules Recommended</div>
        </div>
        <div className="summary-card">
          <div className="summary-number">{Object.keys(modulesByPhase).length}</div>
          <div className="summary-label">Implementation Phases</div>
        </div>
      </div>

      <div className="implementation-strategy">
        <h3>📋 Implementation Strategy</h3>
        <p>{plan.implementation_strategy}</p>
      </div>

      <div className="modules-by-phase">
        <h3>🗓️ Implementation Roadmap</h3>
        {Object.keys(modulesByPhase).sort((a, b) => a - b).map(phase => (
          <div key={phase} className="phase-section">
            <h4 className="phase-header">
              Phase {phase}
              {phase === '1' && ' - Foundation'}
              {phase === '2' && ' - Core Operations'}
              {phase === '3' && ' - Advanced Features'}
            </h4>
            <div className="modules-grid">
              {modulesByPhase[phase].map((rec, idx) => (
                <div
                  key={idx}
                  className={`module-card ${expandedModule === `${phase}-${idx}` ? 'expanded' : ''}`}
                  onClick={() => setExpandedModule(
                    expandedModule === `${phase}-${idx}` ? null : `${phase}-${idx}`
                  )}
                >
                  <div className="module-card-header">
                    <div className="module-title">
                      <span className="module-emoji">{getCategoryEmoji(rec.module.category)}</span>
                      <span className="module-name">{rec.module.name}</span>
                    </div>
                    <div className="module-badges">
                      <span
                        className="priority-badge"
                        style={{ backgroundColor: getPriorityColor(rec.priority) }}
                      >
                        {getPriorityEmoji(rec.priority)} {rec.priority}
                      </span>
                    </div>
                  </div>

                  <div className="module-meta">
                    <span className="module-category">{rec.module.category}</span>
                    <span className="module-complexity">Complexity: {rec.module.complexity}</span>
                  </div>

                  <p className="module-description">{rec.module.description}</p>

                  {expandedModule === `${phase}-${idx}` && (
                    <div className="module-details">
                      <div className="reasoning-section">
                        <strong>Why recommended:</strong>
                        <p>{rec.reasoning}</p>
                      </div>

                      {rec.module.dependencies.length > 0 && (
                        <div className="dependencies-section">
                          <strong>Dependencies:</strong>
                          <div className="dependencies-list">
                            {rec.module.dependencies.map((dep, i) => (
                              <span key={i} className="dependency-tag">{dep}</span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  <div className="module-footer">
                    <span className="click-hint">
                      {expandedModule === `${phase}-${idx}` ? '▼ Click to collapse' : '▶ Click for details'}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ERPPlanDisplay;

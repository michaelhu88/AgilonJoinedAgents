import React, { useState, useEffect, useRef } from 'react';
import './ChatInterface.css';

const ChatInterface = ({ onPlanGenerated, industries }) => {
  // Simple markdown-to-JSX converter for basic formatting
  const formatMessage = (text) => {
    if (!text) return text;

    // Split by newlines to preserve formatting
    const lines = text.split('\n');

    return lines.map((line, lineIndex) => {
      // Handle bold text (**text**)
      let parts = line.split(/(\*\*.*?\*\*)/g);
      parts = parts.map((part, i) => {
        if (part.startsWith('**') && part.endsWith('**')) {
          return <strong key={i}>{part.slice(2, -2)}</strong>;
        }
        // Handle italic text (*text*)
        const italicParts = part.split(/(\*.*?\*)/g);
        return italicParts.map((iPart, j) => {
          if (iPart.startsWith('*') && iPart.endsWith('*') && iPart.length > 2) {
            return <em key={`${i}-${j}`}>{iPart.slice(1, -1)}</em>;
          }
          return iPart;
        });
      });

      return (
        <span key={lineIndex}>
          {parts}
          {lineIndex < lines.length - 1 && <br />}
        </span>
      );
    });
  };

  const [messages, setMessages] = useState([]);
  const [currentStep, setCurrentStep] = useState(0);
  const [isTyping, setIsTyping] = useState(false);
  const [userInput, setUserInput] = useState('');
  const [businessData, setBusinessData] = useState({
    company_name: '',
    industry: '',
    company_size: '',
    business_description: '',
    website_url: ''
  });
  const [suggestedModules, setSuggestedModules] = useState([]);
  const [isAwaitingModuleConfirmation, setIsAwaitingModuleConfirmation] = useState(false);
  const [isProcessingModules, setIsProcessingModules] = useState(false);
  const [isAnalyzingWebsite, setIsAnalyzingWebsite] = useState(false);
  const [needsManualDescription, setNeedsManualDescription] = useState(false);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Expose reset function for declining plans
  useEffect(() => {
    window.resetToModuleConfirmation = () => {
      // Remove the last 2 messages (user "yes" and bot "Perfect! Let me analyze...")
      setMessages(prev => prev.slice(0, -2));
      // Go back to awaiting module confirmation
      setIsAwaitingModuleConfirmation(true);
      setIsTyping(false);
    };

    return () => {
      delete window.resetToModuleConfirmation;
    };
  }, []);

  const companySizes = [
    { value: 'small', label: 'Small (1-50 employees)' },
    { value: 'medium', label: 'Medium (51-500 employees)' },
    { value: 'large', label: 'Large (501-5000 employees)' },
    { value: 'enterprise', label: 'Enterprise (5000+ employees)' }
  ];

  const questions = [
    {
      id: 'welcome',
      text: "Hi! I'm your ERP Planning Assistant. I'll help you find the perfect ERP modules for your business. Let's get started!",
      type: 'message'
    },
    {
      id: 'company_name',
      text: "What's your company name?",
      type: 'text',
      field: 'company_name'
    },
    {
      id: 'industry',
      text: "What industry are you in? (e.g., software, retail, restaurant, manufacturing)",
      type: 'text',
      field: 'industry'
    },
    {
      id: 'company_size',
      text: "How large is your company? (e.g., 30 employees, small startup, 200 people)",
      type: 'text',
      field: 'company_size'
    },
    {
      id: 'website_url',
      text: "Do you have a website? If yes, please share the URL. If no, just type 'no'.",
      type: 'text',
      field: 'website_url'
    }
  ];

  const initialized = useRef(false);

  useEffect(() => {
    // Start conversation (only once)
    if (!initialized.current) {
      initialized.current = true;
      setTimeout(() => {
        askQuestion(0);
      }, 500);
    }
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (inputRef.current && !isTyping) {
      inputRef.current.focus();
    }
  }, [currentStep, isTyping]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const addMessage = (text, sender, options = null, delay = 0) => {
    setTimeout(() => {
      setMessages(prev => [...prev, { text, sender, options, timestamp: new Date() }]);
      setIsTyping(false);
    }, delay);
  };

  const askQuestion = (stepIndex) => {
    if (stepIndex >= questions.length) {
      // All questions answered, generate plan
      generatePlan();
      return;
    }

    const question = questions[stepIndex];
    setIsTyping(true);

    setTimeout(() => {
      if (question.type === 'message') {
        addMessage(question.text, 'bot', null, 800);
        setTimeout(() => {
          setCurrentStep(stepIndex + 1);
          askQuestion(stepIndex + 1);
        }, 1300);
      } else if (question.type === 'select') {
        addMessage(question.text, 'bot', question.options, 800);
      } else {
        addMessage(question.text, 'bot', null, 800);
      }
    }, 500);
  };

  const handleOptionClick = (field, value, label) => {
    // Add user's choice to chat
    addMessage(label, 'user');

    // Update business data
    setBusinessData(prev => ({ ...prev, [field]: value }));

    // Move to next question
    setTimeout(() => {
      setCurrentStep(prev => prev + 1);
      askQuestion(currentStep + 1);
    }, 600);
  };

  const handleTextSubmit = async (e) => {
    e.preventDefault();

    if (!userInput.trim()) return;

    // Check if we're waiting for module confirmation
    if (isAwaitingModuleConfirmation) {
      // Add user's response to chat
      addMessage(userInput, 'user');

      const response = userInput;
      setUserInput('');

      // Handle the module confirmation response
      setTimeout(() => {
        handleModuleConfirmation(response);
      }, 600);
      return;
    }

    // Check if waiting for manual business description
    if (needsManualDescription) {
      // Add user's response to chat
      addMessage(userInput, 'user');

      // Update business data with manual description
      const updatedData = { ...businessData, business_description: userInput };
      setBusinessData(updatedData);
      setUserInput('');
      setNeedsManualDescription(false);

      // Proceed to module suggestions
      setTimeout(() => {
        suggestModules(updatedData);
      }, 600);
      return;
    }

    const question = questions[currentStep];

    // Add user's response to chat
    addMessage(userInput, 'user');

    // Update business data with the new value
    const updatedData = { ...businessData, [question.field]: userInput };
    setBusinessData(updatedData);

    // Clear input
    setUserInput('');

    // Special handling for website URL question
    if (question.id === 'website_url') {
      const response = userInput.trim().toLowerCase();

      // Check if user said "no" or similar
      if (response === 'no' || response === 'nope' || response === 'no website' || response === "don't have one" || response === "i don't have one") {
        // Ask for manual description
        setTimeout(() => {
          setIsTyping(true);
          addMessage("No problem! Please tell me about your business. What products or services do you offer?", 'bot', null, 800);
          setNeedsManualDescription(true);
        }, 600);
      } else {
        // Assume it's a URL, try to analyze it
        setTimeout(() => {
          analyzeWebsite(userInput, updatedData);
        }, 600);
      }
    } else if (currentStep === questions.length - 1) {
      // Last question - suggest modules first
      setTimeout(() => {
        suggestModules(updatedData);
      }, 600);
    } else {
      // Move to next question
      setTimeout(() => {
        setCurrentStep(prev => prev + 1);
        askQuestion(currentStep + 1);
      }, 600);
    }
  };

  const analyzeWebsite = async (url, currentData) => {
    setIsTyping(true);
    setIsAnalyzingWebsite(true);
    addMessage("Great! Let me analyze your website to understand your business...", 'bot', null, 800);

    try {
      const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
      const response = await fetch(`${API_BASE_URL}/api/analyze-website`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          url: url,
          company_name: currentData.company_name,
          industry: currentData.industry,
          company_size: currentData.company_size
        })
      });

      const data = await response.json();

      if (data.success && data.business_description) {
        // Update business data with the analyzed description
        const updatedData = { ...currentData, business_description: data.business_description };
        setBusinessData(updatedData);

        // Show what we learned
        setTimeout(() => {
          addMessage(`Perfect! I analyzed your website and here's what I understand about your business:\n\n"${data.business_description}"`, 'bot', null, 800);

          // Proceed to module suggestions
          setTimeout(() => {
            suggestModules(updatedData);
          }, 2000);
        }, 1500);
      } else {
        // Failed to analyze, ask for manual input
        addMessage("I had trouble analyzing that website. Could you please tell me about your business instead?", 'bot', null, 1500);
        setTimeout(() => {
          setNeedsManualDescription(true);
        }, 2000);
      }
    } catch (error) {
      console.error('Error analyzing website:', error);
      addMessage("I had trouble analyzing that website. Could you please tell me about your business instead?", 'bot', null, 1500);
      setTimeout(() => {
        setNeedsManualDescription(true);
      }, 2000);
    } finally {
      setIsAnalyzingWebsite(false);
    }
  };

  const suggestModules = async (finalData) => {
    setIsTyping(true);
    setIsProcessingModules(true);
    addMessage("Great! Let me identify 5 core ERP modules for your business based on industry best practices...", 'bot', null, 800);

    try {
      const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

      // Call the unified suggest-modules endpoint (uses GeneralizedPlanningAgent with trust_factor=1.0)
      const response = await fetch(`${API_BASE_URL}/api/suggest-modules`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          business_profile: finalData || businessData
        })
      });

      const data = await response.json();

      if (data.success && data.suggested_modules) {
        setSuggestedModules(data.suggested_modules);

        // Display the suggested modules
        setTimeout(() => {
          displayModuleSuggestions(data.suggested_modules);
        }, 1500);
      } else {
        addMessage("I'm sorry, I had trouble generating module suggestions. Let me try creating a full plan instead...", 'bot', null, 1500);
        setTimeout(() => {
          generatePlan(finalData);
        }, 2000);
      }
    } catch (error) {
      console.error('Error suggesting modules:', error);
      addMessage("I'm sorry, I had trouble generating module suggestions. Let me try creating a full plan instead...", 'bot', null, 1500);
      setTimeout(() => {
        generatePlan(finalData);
      }, 2000);
    } finally {
      setIsProcessingModules(false);
    }
  };


  const displayModuleSuggestions = (modules) => {
    setIsTyping(true);

    // Create a special message object with module cards
    const message = {
      type: 'module-cards',
      modules: modules,
      text: `Based on your business, I recommend these ${modules.length} core modules:`
    };

    setTimeout(() => {
      setMessages(prev => [...prev, {
        text: message,
        sender: 'bot',
        options: null,
        timestamp: new Date(),
        isModuleCards: true
      }]);
      setIsTyping(false);
      setIsAwaitingModuleConfirmation(true);
    }, 800);
  };

  const handleModuleConfirmation = async (userResponse) => {
    const response = userResponse.toLowerCase().trim();

    // Get current module list
    let selectedModules = suggestedModules.map(m => m.module_id);

    // Check for positive confirmation
    const confirmationKeywords = ['yes', 'yup', 'yeah', 'yep', 'sure', 'sounds good', 'looks good', 'perfect', 'great', 'ok', 'okay', 'good'];
    const isConfirmed = confirmationKeywords.some(keyword => response === keyword || response.startsWith(keyword + ' ') || response.endsWith(' ' + keyword));

    if (isConfirmed) {
      // User confirmed, proceed with current modules
      setIsAwaitingModuleConfirmation(false);
      generatePlan(businessData, selectedModules);
    } else {
      // User wants to refine modules or gave specific feedback
      setIsTyping(true);
      setIsProcessingModules(true);
      addMessage("Got it! Let me refine the module suggestions for you...", 'bot', null, 800);

      try {
        const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
        const refineResponse = await fetch(`${API_BASE_URL}/api/refine-modules`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            business_profile: businessData,
            current_modules: suggestedModules.map(m => m.module_id),
            user_feedback: userResponse
          })
        });

        const data = await refineResponse.json();

        if (data.success && data.suggested_modules) {
          setSuggestedModules(data.suggested_modules);

          // Display the refined modules
          setTimeout(() => {
            displayModuleSuggestions(data.suggested_modules);
          }, 1500);
        } else {
          addMessage("I'm sorry, I had trouble refining the modules. Let me proceed with the current suggestions...", 'bot', null, 1500);
          setTimeout(() => {
            generatePlan(businessData, suggestedModules.map(m => m.module_id));
          }, 2000);
        }
      } catch (error) {
        console.error('Error refining modules:', error);
        addMessage("I'm sorry, I had trouble refining the modules. Let me proceed with the current suggestions...", 'bot', null, 1500);
        setTimeout(() => {
          generatePlan(businessData, suggestedModules.map(m => m.module_id));
        }, 2000);
      } finally {
        setIsProcessingModules(false);
      }
    }
  };

  const generatePlan = (finalData, confirmedModules = null) => {
    setIsTyping(true);
    addMessage("Perfect! Let me analyze your business and create a customized ERP plan for you. This will take a moment...", 'bot', null, 800);

    setTimeout(() => {
      // Use finalData if provided, otherwise use state
      onPlanGenerated(finalData || businessData, confirmedModules);
    }, 1500);
  };

  const currentQuestion = questions[currentStep];
  const showInput = (
    (currentQuestion && (currentQuestion.type === 'text' || currentQuestion.type === 'textarea') && !isTyping) ||
    (isAwaitingModuleConfirmation && !isTyping && !isProcessingModules) ||
    (needsManualDescription && !isTyping && !isAnalyzingWebsite)
  );

  return (
    <div className="chat-interface">
      <div className="chat-messages">
        {messages.map((message, index) => (
          <div key={index} className={`message-wrapper ${message.sender}`}>
            {message.isModuleCards ? (
              // Special rendering for module cards
              <div className="module-cards-container">
                <div className="module-cards-header">
                  {message.text.text}
                </div>
                <div className="module-cards-grid">
                  {message.text.modules.map((module, idx) => (
                    <div key={idx} className="module-card">
                      <div className="module-card-header">
                        <span className="module-number">{idx + 1}</span>
                        <h3 className="module-name">{module.name}</h3>
                      </div>
                      <p className="module-description">{module.description}</p>
                      <div className="module-reasoning">
                        <strong>Why:</strong> {module.reasoning}
                      </div>
                    </div>
                  ))}
                </div>
                <div className="module-cards-footer">
                  Does this sound good? You can say "yes" to proceed, or let me know if you'd like to add, remove, or change any modules.
                </div>
              </div>
            ) : (
              <div className={`message ${message.sender}`}>
                <div className="message-text">{formatMessage(message.text)}</div>
                {message.options && (
                  <div className="message-options">
                    {Array.isArray(message.options) ? (
                      // Array of objects (company size)
                      message.options.map((option, idx) => (
                        <button
                          key={idx}
                          className="option-button"
                          onClick={() => handleOptionClick(
                            currentQuestion.field,
                            option.value,
                            option.label
                          )}
                        >
                          {option.label}
                        </button>
                      ))
                    ) : (
                      // Object (industries)
                      Object.entries(message.options).map(([value, label], idx) => (
                        <button
                          key={idx}
                          className="option-button"
                          onClick={() => handleOptionClick(
                            currentQuestion.field,
                            value,
                            label
                          )}
                        >
                          {label}
                        </button>
                      ))
                    )}
                  </div>
                )}
              </div>
            )}
          </div>
        ))}

        {isTyping && (
          <div className="message-wrapper bot">
            <div className="message bot typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>


      {showInput && (
        <div className="chat-input-container">
          <form onSubmit={handleTextSubmit} className="chat-input-form">
            {(currentQuestion && currentQuestion.type === 'textarea') ? (
              <textarea
                ref={inputRef}
                value={userInput}
                onChange={(e) => setUserInput(e.target.value)}
                placeholder="Type your answer..."
                rows="3"
                className="chat-textarea"
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleTextSubmit(e);
                  }
                }}
              />
            ) : (
              <input
                ref={inputRef}
                type="text"
                value={userInput}
                onChange={(e) => setUserInput(e.target.value)}
                placeholder={
                  isAwaitingModuleConfirmation
                    ? "Type 'yes' to proceed or suggest changes..."
                    : needsManualDescription
                    ? "Describe your business..."
                    : "Type your answer..."
                }
                className="chat-input"
              />
            )}
            <button type="submit" className="chat-send-button">
              <span>→</span>
            </button>
          </form>
        </div>
      )}
    </div>
  );
};

export default ChatInterface;

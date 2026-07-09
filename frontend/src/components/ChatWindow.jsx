import React, { useState, useRef, useEffect } from 'react';

const SUGGESTIONS = [
  'Tell me about DPIIT Internship Scheme',
  'Eligibility criteria for Pradhan Mantri Awaas Yojana',
  'Application process of Kisan Credit Scheme',
  'Schemes for students?',
];

function BotAvatar() {
  return (
    <div className="ms-bot-avatar">my</div>
  );
}

function UserAvatar() {
  return (
    <div className="ms-user-avatar">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
        <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
        <circle cx="12" cy="7" r="4"/>
      </svg>
    </div>
  );
}

function ResultCard({ result }) {
  if (!result) return null;
  const { scheme_name, status, reasons = [], required_documents = [], application_steps = [] } = result;
  const badgeClass = status === 'eligible' ? 'ms-badge-eligible' : status === 'not_eligible' ? 'ms-badge-ineligible' : 'ms-badge-missing';
  const badgeLabel = status === 'eligible' ? 'Eligible' : status === 'not_eligible' ? 'Not Eligible' : 'More Info Needed';

  return (
    <div className="ms-result-card">
      <div className="ms-result-header">
        <span className="ms-result-name">{scheme_name}</span>
        <span className={badgeClass}>{badgeLabel}</span>
      </div>
      <div className="ms-result-body">
        {reasons.map((r, i) => <div key={i} className="ms-result-reason">{r}</div>)}
        {status === 'eligible' && required_documents.length > 0 && (
          <div>
            <div className="ms-result-section-title">Required Documents</div>
            <ul className="ms-doc-list">{required_documents.map((d, i) => <li key={i}>{d}</li>)}</ul>
          </div>
        )}
        {status === 'eligible' && application_steps.length > 0 && (
          <div>
            <div className="ms-result-section-title">How to Apply</div>
            <ol className="ms-step-list">{application_steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
          </div>
        )}
      </div>
    </div>
  );
}

export default function ChatWindow({ userProfile, onProfileChange, onResetProfile, onClose }) {
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'bot',
      isIntro: true,
      text: "Hi! I am your assistant, here to help you find eligible government schemes and provide information on eligibility criteria, the application process, required documents, and more for various schemes.",
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [lang, setLang] = useState('en-US');
  const [sessionId] = useState(() => `s_${Date.now()}`);
  const [showSuggestions, setShowSuggestions] = useState(true);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const sendMessage = async (text) => {
    const msg = (text || inputValue).trim();
    if (!msg || isLoading) return;

    setShowSuggestions(false);
    setMessages(prev => [...prev, { id: Date.now(), sender: 'user', text: msg }]);
    if (!text) setInputValue('');
    setIsLoading(true);

    try {
      const res = await fetch('http://127.0.0.1:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: msg, session_id: sessionId, mode: 'auto', user_profile: userProfile }),
      });

      if (!res.ok) throw new Error('Server error');
      const data = await res.json();

      if (data.user_profile) onProfileChange(data.user_profile);

      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        sender: 'bot',
        text: data.answer,
        eligibilityResult: data.eligibility_result,
        citations: data.citations,
      }]);
    } catch {
      setMessages(prev => [...prev, {
        id: Date.now() + 2,
        sender: 'bot',
        text: "I'm having trouble connecting to the server. Please make sure the backend is running on port 8000.",
      }]);
    } finally {
      setIsLoading(false);
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  };

  const handleReset = () => {
    setMessages([{
      id: Date.now(),
      sender: 'bot',
      isIntro: true,
      text: "Hi! I am your assistant, here to help you find eligible government schemes and provide information on eligibility criteria, the application process, required documents, and more for various schemes.",
    }]);
    setShowSuggestions(true);
    onResetProfile();
  };

  return (
    <div className="ms-chat-overlay">
      {/* Backdrop */}
      <div className="ms-chat-backdrop" onClick={onClose} />

      {/* Panel */}
      <div className="ms-chat-panel">
        {/* Header */}
        <div className="ms-chat-header">
          <div className="ms-chat-header-left">
            <span className="ms-chat-logo-text">myScheme</span>
            <span className="ms-chat-badge">Chat</span>
          </div>
          <div className="ms-chat-header-actions">
            {/* Language toggle */}
            <select
              style={{ border: 'none', background: 'transparent', fontSize: 12, color: '#6B7280', cursor: 'pointer', outline: 'none' }}
              value={lang}
              onChange={e => setLang(e.target.value)}
              title="Select language"
            >
              <option value="en-US">EN</option>
              <option value="hi-IN">हि</option>
              <option value="ta-IN">த</option>
              <option value="te-IN">తె</option>
              <option value="bn-IN">বা</option>
            </select>
            {/* Expand (decorative) */}
            <button className="ms-chat-icon-btn" title="Expand">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/>
              </svg>
            </button>
            {/* Close */}
            <button className="ms-chat-icon-btn" onClick={onClose} title="Close">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M18 6 6 18M6 6l12 12"/>
              </svg>
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="ms-messages">
          {messages.map(msg => (
            <div key={msg.id} className={`ms-msg-row ${msg.sender === 'user' ? 'user' : ''}`}>
              {msg.sender === 'bot' ? <BotAvatar /> : <UserAvatar />}
              <div className="ms-msg-bubble">
                {msg.isIntro && (
                  <>
                    <div className="ms-bot-name">myScheme</div>
                    <div className="ms-bot-description">
                      myScheme is a National Platform that aims to offer one-stop search and discovery of the Government schemes.
                    </div>
                  </>
                )}
                <div style={{ whiteSpace: 'pre-wrap' }}>{msg.text}</div>

                {/* Eligibility Result Cards */}
                {msg.eligibilityResult && (() => {
                  const r = msg.eligibilityResult;
                  if (r.status === 'all_results') {
                    return (
                      <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginTop: 8 }}>
                        {r.eligible?.map((res, i) => <ResultCard key={`e${i}`} result={{ ...res, status: 'eligible' }} />)}
                        {r.missing_info?.map((res, i) => <ResultCard key={`m${i}`} result={{ ...res, status: 'missing_info' }} />)}
                        {r.ineligible?.map((res, i) => <ResultCard key={`n${i}`} result={{ ...res, status: 'not_eligible' }} />)}
                      </div>
                    );
                  }
                  return <ResultCard result={r} />;
                })()}

                {/* Citations */}
                {msg.citations?.length > 0 && (
                  <div className="ms-citations">
                    {msg.citations.map((c, i) => (
                      <span key={i} className="ms-cite-tag">
                        {c.source_file.split(/[/\\]/).pop()}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {/* Quick suggestions shown after intro */}
          {showSuggestions && (
            <div style={{ paddingLeft: 46 }}>
              <div className="ms-suggestions">
                {SUGGESTIONS.map((s, i) => (
                  <button key={i} className="ms-suggestion-chip" onClick={() => sendMessage(s)}>
                    {s}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Typing indicator */}
          {isLoading && (
            <div className="ms-msg-row">
              <BotAvatar />
              <div className="ms-msg-bubble">
                <div className="ms-typing">
                  <div className="ms-typing-dot" />
                  <div className="ms-typing-dot" />
                  <div className="ms-typing-dot" />
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Reset Chat */}
        <div className="ms-chat-reset">
          <button className="ms-chat-reset-btn" onClick={handleReset}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>
              <path d="M3 3v5h5"/>
            </svg>
            Reset Chat
          </button>
        </div>

        {/* Input Bar */}
        <div className="ms-input-bar">
          <div className="ms-input-wrap">
            <input
              ref={inputRef}
              className="ms-chat-input"
              type="text"
              placeholder="Type something..."
              value={inputValue}
              onChange={e => setInputValue(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && sendMessage()}
              disabled={isLoading}
            />

            {/* Mic button */}
            <button
              className="ms-input-btn"
              title="Voice input"
              onClick={() => {
                const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
                if (!SR) return;
                const rec = new SR();
                rec.lang = lang;
                rec.onresult = e => {
                  const t = e.results[0][0].transcript;
                  sendMessage(t);
                };
                rec.start();
              }}
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>
                <path d="M19 10a1 1 0 0 0-2 0 5 5 0 0 1-10 0 1 1 0 0 0-2 0 7 7 0 0 0 6 6.92V21a1 1 0 1 0 2 0v-4.08A7 7 0 0 0 19 10Z"/>
              </svg>
            </button>

            {/* Language toggle icon */}
            <button
              className="ms-input-btn"
              title="Translate / Language"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M5 8l6 6"/>
                <path d="m4 14 6-6 2-3"/>
                <path d="M2 5h12"/>
                <path d="M7 2h1"/>
                <path d="m22 22-5-10-5 10"/>
                <path d="M14 18h6"/>
              </svg>
            </button>

            {/* Send button */}
            <button
              className="ms-send-btn"
              onClick={() => sendMessage()}
              disabled={isLoading || !inputValue.trim()}
              title="Send"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                <path d="M3.105 2.289a.75.75 0 00-.826.95l1.414 4.926A1.5 1.5 0 005.135 9.25h6.115a.75.75 0 010 1.5H5.135a1.5 1.5 0 00-1.442 1.086l-1.414 4.926a.75.75 0 00.826.95 28.896 28.896 0 0015.293-7.154.75.75 0 000-1.114A28.897 28.897 0 003.105 2.289z"/>
              </svg>
            </button>
          </div>
          <p className="ms-input-disclaimer">
            *myScheme assistant can make mistakes. Consider checking important information.
          </p>
        </div>
      </div>
    </div>
  );
}
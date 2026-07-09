import React, { useEffect, useRef } from 'react';

const CATEGORIES = [
  { icon: '🌾', name: 'Agriculture, Rural\n& Environment',      count: '852 Schemes'  },
  { icon: '🏛️', name: 'Banking, Financial\nServices & Insurance', count: '329 Schemes'  },
  { icon: '🤝', name: 'Business &\nEntrepreneurship',            count: '763 Schemes'  },
  { icon: '🎓', name: 'Education &\nLearning',                   count: '1,108 Schemes'},
  { icon: '❤️', name: 'Health &\nWellness',                     count: '286 Schemes'  },
  { icon: '🏠', name: 'Housing &\nShelter',                      count: '136 Schemes'  },
  { icon: '⚖️', name: 'Public Safety, Law\n& Justice',          count: '34 Schemes'   },
  { icon: '🔬', name: 'Science, IT &\nCommunications',           count: '118 Schemes'  },
  { icon: '🛠️', name: 'Skills &\nEmployment',                   count: '400 Schemes'  },
  { icon: '✊', name: 'Social Welfare &\nEmpowerment',            count: '1,447 Schemes'},
  { icon: '🏏', name: 'Sports &\nCulture',                       count: '271 Schemes'  },
  { icon: '🚌', name: 'Transport &\nInfrastructure',             count: '104 Schemes'  },
  { icon: '🌍', name: 'Travel &\nTourism',                       count: '96 Schemes'   },
  { icon: '🔧', name: 'Utility &\nSanitation',                   count: '58 Schemes'   },
  { icon: '👩', name: 'Women and\nChild',                        count: '470 Schemes'  },
];

export default function LandingPage({ onOpenChat }) {
  const headerRef = useRef(null);

  useEffect(() => {
    const header = headerRef.current;
    const onScroll = () => {
      if (header) header.classList.toggle('scrolled', window.scrollY > 10);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  return (
    <div style={{ minHeight: '100vh', background: '#fff' }}>
      {/* ── Navbar ── */}
      <nav className="ms-navbar" ref={headerRef}>
        <div className="ms-navbar-inner">
          {/* Logo */}
          <div className="ms-logo">
            <span className="ms-logo-text">my<span style={{ color: '#1B5E35' }}>Scheme</span></span>
            <div className="ms-logo-divider" />
            <div className="ms-logo-di">
              <div style={{ color: '#f97316', fontWeight: 700, fontSize: 9 }}>Digital</div>
              <div style={{ fontSize: 9 }}>India</div>
            </div>
          </div>

          {/* Search */}
          <div className="ms-search">
            <input
              className="ms-search-input"
              placeholder="Enter scheme name to search..."
              type="text"
            />
            <svg className="ms-search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
            </svg>
          </div>

          {/* Actions */}
          <div className="ms-navbar-actions">
            <button className="ms-btn-signin">
              Sign In
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <path d="M5 12h14M12 5l7 7-7 7"/>
              </svg>
            </button>
            <button className="ms-btn-lang">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
              </svg>
              English
            </button>
          </div>
        </div>
      </nav>

      {/* ── Hero Banner ── */}
      <section className="ms-hero">
        <div className="ms-hero-inner">
          <div className="ms-hero-left">
            <div className="ms-hero-tag">
              <svg width="10" height="10" viewBox="0 0 24 24" fill="currentColor">
                <circle cx="12" cy="12" r="4"/>
              </svg>
              AI-Powered · Voice & Text · Multilingual
            </div>
            <h1 className="ms-hero-h1">
              Every citizen deserves<br />to know their{' '}
              <em style={{ fontStyle: 'italic', color: '#86EFAC' }}>rights.</em>
            </h1>
            <p className="ms-hero-sub">
              SchemeBot helps you discover government welfare schemes, instantly verify your eligibility,
              and understand the exact steps to apply — in your own language.
            </p>
            <button className="ms-btn-hero" onClick={onOpenChat} id="hero-cta">
              Find Schemes For You
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <path d="M5 12h14M12 5l7 7-7 7"/>
              </svg>
            </button>
            <p className="ms-hero-hashtag">#GOVERNMENTSCHEMES / #SCHEMEBOT</p>
          </div>

          <div className="ms-hero-right">
            {[
              { icon: '📋', num: '4,740+', label: 'Total Schemes Available' },
              { icon: '🏛️', num: '690+',   label: 'Central Schemes' },
              { icon: '🗺️', num: '4,050+', label: 'State & UT Schemes' },
            ].map((item, i) => (
              <div key={i} className="ms-hero-card">
                <div className="ms-hero-card-icon">{item.icon}</div>
                <div>
                  <div className="ms-hero-card-num">{item.num}</div>
                  <div className="ms-hero-card-label">{item.label}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Stats Bar ── */}
      <div className="ms-stats-bar">
        <div className="ms-stats-inner">
          {[
            { num: '4740+', label: 'Total Schemes', arrow: 'Total Schemes →' },
            { num: '690+',  label: 'Central Schemes', arrow: 'Central Schemes →' },
            { num: '4050+', label: 'State & UT Schemes', arrow: 'State Schemes →' },
          ].map((s, i) => (
            <div key={i} className="ms-stat-item">
              <div className="ms-stat-num">{s.num}</div>
              <div className="ms-stat-label">{s.label}</div>
              <div className="ms-stat-arrow">
                {s.arrow}
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M5 12h14M12 5l7 7-7 7"/>
                </svg>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* ── Category Section ── */}
      <section className="ms-categories">
        <div className="ms-categories-inner">
          {/* Tabs */}
          <div className="ms-section-tabs">
            <button className="ms-tab active">Categories</button>
            <button className="ms-tab">States/UTs</button>
            <button className="ms-tab">Central Ministries</button>
          </div>

          <h2 className="ms-section-title">Find schemes based<br />on categories</h2>

          <div className="ms-cat-grid">
            {CATEGORIES.map((cat, i) => (
              <div key={i} className="ms-cat-item" role="button" tabIndex={0}>
                <div className="ms-cat-icon-wrap">{cat.icon}</div>
                <div className="ms-cat-count">{cat.count}</div>
                <div className="ms-cat-name" style={{ whiteSpace: 'pre-line' }}>{cat.name}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Footer ── */}
      <footer className="ms-footer">
        © {new Date().getFullYear()} SchemeBot — AI Public Service Assistant &nbsp;·&nbsp;
        For informational guidance only. Verify eligibility on official government portals before applying.
      </footer>

      {/* ── Floating Chat FAB ── */}
      <button className="ms-chat-fab" onClick={onOpenChat} title="Open SchemeBot Assistant" id="chat-fab">
        <svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor">
          <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z"/>
        </svg>
      </button>
    </div>
  );
}

import React from "react";

export function ResultCard({ result }) {
  if (!result) return null;

  const {
    scheme_name,
    status,
    reasons = [],
    required_documents = [],
    application_steps = []
  } = result;

  const badgeClass =
    status === "eligible" ? "badge-eligible" :
      status === "not_eligible" ? "badge-ineligible" :
        "badge-missing";

  const badgeLabel =
    status === "eligible" ? "Eligible" :
      status === "not_eligible" ? "Not Eligible" :
        "More Info Needed";

  return (
    <div className="result-card">
      <div className="result-card-header">
        <span className="result-scheme-name">{scheme_name}</span>
        <span className={`status-badge ${badgeClass}`}>{badgeLabel}</span>
      </div>

      <div className="result-card-body">
        {/* Reasons */}
        {reasons.length > 0 && (
          <div className="result-reasons">
            {reasons.map((r, i) => <p key={i}>{r}</p>)}
          </div>
        )}

        {/* Documents */}
        {status === "eligible" && required_documents.length > 0 && (
          <div>
            <div className="result-section-title">Required Documents</div>
            <ul className="docs-list">
              {required_documents.map((d, i) => <li key={i}>{d}</li>)}
            </ul>
          </div>
        )}

        {/* Steps */}
        {status === "eligible" && application_steps.length > 0 && (
          <div>
            <div className="result-section-title">How to Apply</div>
            <ol className="steps-list">
              {application_steps.map((s, i) => <li key={i}>{s}</li>)}
            </ol>
          </div>
        )}
      </div>
    </div>
  );
}

export default ResultCard;

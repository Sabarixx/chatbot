import React from "react";

const INDIA_STATES = [
  "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
  "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
  "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
  "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
  "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
  "Delhi", "Jammu and Kashmir", "Ladakh", "Puducherry"
];

export function EligibilityForm({ profile = {}, onChange, onClear }) {
  const update = (e) => {
    const { name, value } = e.target;
    let v = value === "" ? null : value;
    if (name === "age") v = value === "" ? null : parseInt(value, 10);
    if (name === "income") v = value === "" ? null : parseFloat(value);
    onChange({ ...profile, [name]: v });
  };

  return (
    <div className="profile-form">
      {/* Age */}
      <div className="form-row">
        <label className="form-label" htmlFor="pAge">Age (years)</label>
        <input id="pAge" name="age" type="number" min="0" max="120"
          className="form-input" placeholder="e.g. 35"
          value={profile.age ?? ""} onChange={update} />
      </div>

      {/* Income */}
      <div className="form-row">
        <label className="form-label" htmlFor="pIncome">Annual Income (₹)</label>
        <input id="pIncome" name="income" type="number" min="0"
          className="form-input" placeholder="e.g. 150000"
          value={profile.income ?? ""} onChange={update} />
      </div>

      {/* Category */}
      <div className="form-row">
        <label className="form-label" htmlFor="pCat">Social Category</label>
        <select id="pCat" name="category" className="form-input select-field"
          value={profile.category ?? ""} onChange={update}>
          <option value="">— Select —</option>
          <option value="General">General</option>
          <option value="OBC">OBC</option>
          <option value="SC">SC</option>
          <option value="ST">ST</option>
        </select>
      </div>

      {/* State */}
      <div className="form-row">
        <label className="form-label" htmlFor="pState">State</label>
        <select id="pState" name="state" className="form-input select-field"
          value={profile.state ?? ""} onChange={update}>
          <option value="">— Select State —</option>
          {INDIA_STATES.map(s => <option key={s} value={s}>{s}</option>)}
        </select>
      </div>

      {/* Occupation */}
      <div className="form-row">
        <label className="form-label" htmlFor="pOcc">Occupation</label>
        <input id="pOcc" name="occupation" type="text"
          className="form-input" placeholder="e.g. Farmer, Student"
          value={profile.occupation ?? ""} onChange={update} />
      </div>

      {/* Gender */}
      <div className="form-row">
        <label className="form-label" htmlFor="pGender">Gender</label>
        <select id="pGender" name="gender" className="form-input select-field"
          value={profile.gender ?? ""} onChange={update}>
          <option value="">— Select —</option>
          <option value="Male">Male</option>
          <option value="Female">Female</option>
          <option value="Other">Other</option>
        </select>
      </div>

      <button type="button" className="btn-clear" onClick={onClear}>
        Reset Profile &amp; Memory
      </button>
    </div>
  );
}

export default EligibilityForm;

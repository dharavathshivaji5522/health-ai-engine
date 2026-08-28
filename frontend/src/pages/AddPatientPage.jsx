import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import {
  UserPlus,
  ArrowLeft,
  CheckCircle,
  AlertCircle,
  Shield,
  HeartPulse,
  Activity,
  FileText,
  Sparkles,
  Phone,
  Mail,
  MapPin,
  Calendar,
  User,
} from 'lucide-react';
import { createPatient } from '../services/api';

export default function AddPatientPage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  // Form State
  const [formData, setFormData] = useState({
    patient_id: '',
    first_name: '',
    middle_name: '',
    last_name: '',
    date_of_birth: '',
    gender: 'female',
    blood_group: 'A+',
    preferred_language: 'English',
    contact_phone: '',
    contact_email: '',
    address: '',
    emergency_contact_name: '',
    emergency_contact_relationship: 'Spouse',
    emergency_contact_phone: '',
    primary_physician: '',
    care_facility: 'Metropolitan General Hospital',
    initial_diagnosis: '',
    insurance_provider: '',
    insurance_policy_number: '',
    insurance_group_number: '',
    allergies_text: '',
    medications_text: '',
    past_history_text: '',
    family_history_text: '',
    social_smoking: 'Never Smoker',
    social_alcohol: 'Social / Occasional',
    social_occupation: '',
    critical_alert_text: '',
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      // Process structured items
      const allergies = formData.allergies_text
        ? formData.allergies_text.split(',').map((s) => ({
            substance: s.trim(),
            reaction: 'Known clinical reaction',
            severity: 'moderate',
            verification_status: 'confirmed',
            type: 'allergy',
          })).filter(a => a.substance)
        : [];

      const pastHistory = formData.past_history_text
        ? formData.past_history_text.split(';').map((c) => ({
            condition: c.trim(),
            diagnosed_year: new Date().getFullYear() - 2,
            status: 'resolved',
            notes: 'Patient self-reported history',
          })).filter(p => p.condition)
        : [];

      const familyHistory = formData.family_history_text
        ? formData.family_history_text.split(';').map((f) => ({
            relationship: 'First-degree relative',
            condition: f.trim(),
            status: 'living',
          })).filter(f => f.condition)
        : [];

      const criticalAlerts = formData.critical_alert_text
        ? formData.critical_alert_text.split(';').map((a) => a.trim()).filter(Boolean)
        : [];

      const payload = {
        patient_id: formData.patient_id.trim() || undefined,
        first_name: formData.first_name.trim(),
        last_name: formData.middle_name.trim()
          ? `${formData.middle_name.trim()} ${formData.last_name.trim()}`
          : formData.last_name.trim(),
        date_of_birth: formData.date_of_birth,
        gender: formData.gender,
        blood_group: formData.blood_group,
        preferred_language: formData.preferred_language,
        contact_phone: formData.contact_phone.trim() || undefined,
        contact_email: formData.contact_email.trim() || undefined,
        address: formData.address.trim() || undefined,
        emergency_contact_name: formData.emergency_contact_name.trim() || undefined,
        emergency_contact_relationship: formData.emergency_contact_relationship.trim() || undefined,
        emergency_contact_phone: formData.emergency_contact_phone.trim() || undefined,
        primary_physician: formData.primary_physician.trim() || undefined,
        care_facility: formData.care_facility.trim() || undefined,
        allergies,
        past_medical_history: pastHistory,
        family_history: familyHistory,
        social_history: {
          smoking_status: formData.social_smoking,
          alcohol_use: formData.social_alcohol,
          occupation: formData.social_occupation.trim() || 'Not specified',
        },
        critical_alerts: criticalAlerts,
        initial_diagnosis: formData.initial_diagnosis.trim() || undefined,
        insurance_provider: formData.insurance_provider.trim() || undefined,
        insurance_policy_number: formData.insurance_policy_number.trim() || undefined,
        insurance_group_number: formData.insurance_group_number.trim() || undefined,
      };

      const newPatient = await createPatient(payload);
      setSuccess(`Patient ${newPatient.first_name} ${newPatient.last_name} created with MRN: ${newPatient.patient_id}`);
      setTimeout(() => {
        navigate(`/patients/${newPatient.id}`);
      }, 1200);
    } catch (err) {
      console.error('Error creating patient', err);
      setError(err.response?.data?.detail || err.message || 'Failed to create patient.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="add-patient-container">
      <div className="page-header-row">
        <div>
          <Link to="/patients" className="back-link">
            <ArrowLeft size={16} />
            Back to Patient Registry
          </Link>
          <h1 className="page-title">Register New Patient</h1>
          <p className="page-subtitle">
            Create an independent clinical record with automated Medical Record Number (MRN) generation and full FHIR R4 backing.
          </p>
        </div>
      </div>

      {error && (
        <div className="alert-box alert-error">
          <AlertCircle size={20} />
          <div>
            <strong>Registration Error:</strong> {error}
          </div>
        </div>
      )}

      {success && (
        <div className="alert-box alert-success">
          <CheckCircle size={20} />
          <div>
            <strong>Success!</strong> {success} — Redirecting to Patient Chart...
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit} className="patient-form">
        {/* Section 1: Identity & Demographics */}
        <div className="form-section-card">
          <div className="section-card-header">
            <User className="section-icon" size={20} />
            <div>
              <h3>1. Patient Identification & Demographics</h3>
              <p>Primary identity, date of birth, and biological characteristics</p>
            </div>
          </div>
          <div className="form-grid">
            <div className="form-group">
              <label>First Name *</label>
              <input
                type="text"
                name="first_name"
                required
                value={formData.first_name}
                onChange={handleChange}
                placeholder="e.g. Jonathan"
              />
            </div>

            <div className="form-group">
              <label>Middle Name (Optional)</label>
              <input
                type="text"
                name="middle_name"
                value={formData.middle_name}
                onChange={handleChange}
                placeholder="e.g. David"
              />
            </div>

            <div className="form-group">
              <label>Last Name *</label>
              <input
                type="text"
                name="last_name"
                required
                value={formData.last_name}
                onChange={handleChange}
                placeholder="e.g. Miller"
              />
            </div>

            <div className="form-group">
              <label>Date of Birth *</label>
              <input
                type="date"
                name="date_of_birth"
                required
                value={formData.date_of_birth}
                onChange={handleChange}
              />
            </div>

            <div className="form-group">
              <label>Gender / Biological Sex *</label>
              <select name="gender" value={formData.gender} onChange={handleChange}>
                <option value="female">Female</option>
                <option value="male">Male</option>
                <option value="other">Other / Non-binary</option>
                <option value="unknown">Unknown</option>
              </select>
            </div>

            <div className="form-group">
              <label>Blood Group</label>
              <select name="blood_group" value={formData.blood_group} onChange={handleChange}>
                <option value="A+">A+ (Rh Positive)</option>
                <option value="A-">A- (Rh Negative)</option>
                <option value="B+">B+ (Rh Positive)</option>
                <option value="B-">B- (Rh Negative)</option>
                <option value="AB+">AB+ (Rh Positive)</option>
                <option value="AB-">AB- (Rh Negative)</option>
                <option value="O+">O+ (Rh Positive)</option>
                <option value="O-">O- (Rh Negative)</option>
              </select>
            </div>

            <div className="form-group">
              <label>Preferred Language</label>
              <input
                type="text"
                name="preferred_language"
                value={formData.preferred_language}
                onChange={handleChange}
                placeholder="e.g. English, Spanish"
              />
            </div>

            <div className="form-group">
              <label>Custom MRN / Patient ID (Leave blank to auto-generate)</label>
              <input
                type="text"
                name="patient_id"
                value={formData.patient_id}
                onChange={handleChange}
                placeholder="e.g. P004-JM91 (Auto-assigned if blank)"
              />
            </div>
          </div>
        </div>

        {/* Section 2: Contact & Emergency Contact */}
        <div className="form-section-card">
          <div className="section-card-header">
            <Phone className="section-icon" size={20} />
            <div>
              <h3>2. Contact & Emergency Details</h3>
              <p>Communication channels and designated emergency contacts</p>
            </div>
          </div>
          <div className="form-grid">
            <div className="form-group">
              <label>Phone Number *</label>
              <input
                type="tel"
                name="contact_phone"
                required
                value={formData.contact_phone}
                onChange={handleChange}
                placeholder="e.g. +1 (555) 432-8901"
              />
            </div>

            <div className="form-group">
              <label>Email Address</label>
              <input
                type="email"
                name="contact_email"
                value={formData.contact_email}
                onChange={handleChange}
                placeholder="e.g. jonathan.miller@example-health.org"
              />
            </div>

            <div className="form-group full-width">
              <label>Residential Address</label>
              <input
                type="text"
                name="address"
                value={formData.address}
                onChange={handleChange}
                placeholder="e.g. 520 Lake Shore Drive, Chicago, IL 60611"
              />
            </div>

            <div className="form-group">
              <label>Emergency Contact Name *</label>
              <input
                type="text"
                name="emergency_contact_name"
                required
                value={formData.emergency_contact_name}
                onChange={handleChange}
                placeholder="e.g. Sarah Miller"
              />
            </div>

            <div className="form-group">
              <label>Relationship</label>
              <input
                type="text"
                name="emergency_contact_relationship"
                value={formData.emergency_contact_relationship}
                onChange={handleChange}
                placeholder="e.g. Spouse, Parent, Sibling"
              />
            </div>

            <div className="form-group">
              <label>Emergency Contact Phone *</label>
              <input
                type="tel"
                name="emergency_contact_phone"
                required
                value={formData.emergency_contact_phone}
                onChange={handleChange}
                placeholder="e.g. +1 (555) 432-8902"
              />
            </div>
          </div>
        </div>

        {/* Section 3: Care Team & Insurance */}
        <div className="form-section-card">
          <div className="section-card-header">
            <Shield className="section-icon" size={20} />
            <div>
              <h3>3. Care Team & Insurance Coverage</h3>
              <p>Primary provider and health insurance policy</p>
            </div>
          </div>
          <div className="form-grid">
            <div className="form-group">
              <label>Primary Attending Physician</label>
              <input
                type="text"
                name="primary_physician"
                value={formData.primary_physician}
                onChange={handleChange}
                placeholder="e.g. Dr. Marcus Brody, MD"
              />
            </div>

            <div className="form-group">
              <label>Care Facility</label>
              <input
                type="text"
                name="care_facility"
                value={formData.care_facility}
                onChange={handleChange}
                placeholder="e.g. Metropolitan General Hospital"
              />
            </div>

            <div className="form-group">
              <label>Insurance Payer / Carrier (Optional)</label>
              <input
                type="text"
                name="insurance_provider"
                value={formData.insurance_provider}
                onChange={handleChange}
                placeholder="e.g. BlueCross BlueShield / Aetna"
              />
            </div>

            <div className="form-group">
              <label>Insurance Policy / Member ID</label>
              <input
                type="text"
                name="insurance_policy_number"
                value={formData.insurance_policy_number}
                onChange={handleChange}
                placeholder="e.g. BCBS-994821"
              />
            </div>
          </div>
        </div>

        {/* Section 4: Initial Clinical History & Alerts */}
        <div className="form-section-card">
          <div className="section-card-header">
            <HeartPulse className="section-icon" size={20} />
            <div>
              <h3>4. Clinical Profile & Safety Alerts (Optional)</h3>
              <p>Allergies, initial diagnosis, past history, and critical clinical precautions</p>
            </div>
          </div>
          <div className="form-grid">
            <div className="form-group full-width">
              <label>Primary Clinical Diagnosis / Reason for Care</label>
              <input
                type="text"
                name="initial_diagnosis"
                value={formData.initial_diagnosis}
                onChange={handleChange}
                placeholder="e.g. Essential Hypertension, Type 2 Diabetes Mellitus"
              />
            </div>

            <div className="form-group full-width">
              <label>Known Allergies (Comma-separated)</label>
              <input
                type="text"
                name="allergies_text"
                value={formData.allergies_text}
                onChange={handleChange}
                placeholder="e.g. Penicillin, Peanuts, Sulfa Drugs"
              />
            </div>

            <div className="form-group full-width">
              <label>Critical Clinical Safety Alerts (Semicolon-separated)</label>
              <input
                type="text"
                name="critical_alert_text"
                value={formData.critical_alert_text}
                onChange={handleChange}
                placeholder="e.g. Severe Penicillin Anaphylaxis Alert; High Bleeding Risk on Anticoagulants"
              />
            </div>

            <div className="form-group">
              <label>Past Medical / Surgical History (Semicolon-separated)</label>
              <input
                type="text"
                name="past_history_text"
                value={formData.past_history_text}
                onChange={handleChange}
                placeholder="e.g. Appendectomy (2015); Cholecystectomy (2018)"
              />
            </div>

            <div className="form-group">
              <label>Family Medical History (Semicolon-separated)</label>
              <input
                type="text"
                name="family_history_text"
                value={formData.family_history_text}
                onChange={handleChange}
                placeholder="e.g. Father: Type 2 Diabetes; Mother: Hypertension"
              />
            </div>

            <div className="form-group">
              <label>Smoking Status</label>
              <select name="social_smoking" value={formData.social_smoking} onChange={handleChange}>
                <option value="Never Smoker">Never Smoker</option>
                <option value="Former Smoker">Former Smoker (Quit)</option>
                <option value="Current Every Day Smoker">Current Every Day Smoker</option>
                <option value="Current Some Day Smoker">Current Some Day Smoker</option>
              </select>
            </div>

            <div className="form-group">
              <label>Alcohol Use</label>
              <select name="social_alcohol" value={formData.social_alcohol} onChange={handleChange}>
                <option value="Non-Drinker">Non-Drinker</option>
                <option value="Social / Occasional">Social / Occasional (1-2 drinks/week)</option>
                <option value="Moderate">Moderate (3-6 drinks/week)</option>
                <option value="Heavy">Heavy</option>
              </select>
            </div>
          </div>
        </div>

        {/* Submit Actions */}
        <div className="form-actions-bar">
          <Link to="/patients" className="btn btn-secondary">
            Cancel
          </Link>
          <button type="submit" disabled={loading} className="btn btn-primary btn-lg">
            <UserPlus size={18} />
            {loading ? 'Registering Patient...' : 'Create Patient Record'}
          </button>
        </div>
      </form>
    </div>
  );
}

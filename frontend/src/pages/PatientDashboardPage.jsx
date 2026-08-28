import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  Users,
  Activity,
  FileText,
  Clock,
  LineChart,
  Shield,
  Share2,
  Calendar,
  Phone,
  Mail,
  MapPin,
  Loader2,
  Pill,
  Sparkles,
  AlertTriangle,
  HeartPulse,
  Thermometer,
  Droplet,
  Scale,
  Wind,
  Stethoscope,
  Syringe,
  Building2,
  UserCheck,
  Globe,
  CheckCircle2,
  History,
  Heart,
  ShieldAlert,
} from 'lucide-react';
import {
  getPatient,
  getPatientClinicalProfile,
  getPatientMedications,
  getPatientObservations,
  getPatientReports,
  getPatientConditions,
  getPatientProcedures,
} from '../services/api';

export default function PatientDashboardPage() {
  const { id } = useParams();
  const [patient, setPatient] = useState(null);
  const [profile, setProfile] = useState(null);
  const [meds, setMeds] = useState([]);
  const [obs, setObs] = useState([]);
  const [reports, setReports] = useState([]);
  const [conditions, setConditions] = useState([]);
  const [procedures, setProcedures] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadData = async () => {
      try {
        const [pData, profData, mData, oData, rData, cData, prData] = await Promise.all([
          getPatient(id),
          getPatientClinicalProfile(id).catch(() => null),
          getPatientMedications(id),
          getPatientObservations(id),
          getPatientReports(id),
          getPatientConditions(id).catch(() => []),
          getPatientProcedures(id).catch(() => []),
        ]);
        setPatient(pData);
        setProfile(profData);
        setMeds(mData);
        setObs(oData);
        setReports(rData);
        setConditions(cData);
        setProcedures(prData);
      } catch (err) {
        console.error('Failed to load patient profile', err);
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, [id]);

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
        <Loader2 size={32} className="animate-spin" color="#0ea5e9" />
      </div>
    );
  }

  if (!patient) {
    return <div className="card">Patient record not found.</div>;
  }

  const vitals = patient.vital_signs_summary || (profile && profile.vital_signs) || {};
  const allergies = patient.allergies || (profile && profile.allergies) || [];
  const pmh = patient.past_medical_history || (profile && profile.past_medical_history) || [];
  const immunizations = patient.immunizations || (profile && profile.immunizations) || [];
  const familyHistory = patient.family_history || (profile && profile.family_history) || [];
  const socialHistory = patient.social_history || (profile && profile.social_history) || {};
  const alerts = patient.critical_alerts || (profile && profile.critical_alerts) || [];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      {/* 1. Patient Demographic Banner */}
      <div
        className="card"
        style={{
          background: 'linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 41, 59, 0.85))',
          border: '1px solid rgba(14, 165, 233, 0.35)',
          boxShadow: '0 8px 32px rgba(0, 0, 0, 0.3)',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '20px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap', marginBottom: '8px' }}>
              <h2 style={{ fontSize: '1.7rem', fontWeight: '800', color: '#fff', margin: 0 }}>
                {patient.first_name} {patient.last_name}
              </h2>
              <span className="badge badge-stored" style={{ fontSize: '0.85rem', padding: '4px 10px' }}>
                MRN: {patient.patient_id}
              </span>
              {patient.blood_group && (
                <span
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                    padding: '3px 8px',
                    borderRadius: '6px',
                    background: 'rgba(239, 68, 68, 0.15)',
                    color: '#f87171',
                    fontSize: '0.8rem',
                    fontWeight: '700',
                    border: '1px solid rgba(239, 68, 68, 0.3)',
                  }}
                >
                  <Droplet size={12} /> Blood Group: {patient.blood_group}
                </span>
              )}
              {patient.preferred_language && (
                <span
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                    padding: '3px 8px',
                    borderRadius: '6px',
                    background: 'rgba(56, 189, 248, 0.15)',
                    color: '#38bdf8',
                    fontSize: '0.8rem',
                    fontWeight: '600',
                    border: '1px solid rgba(56, 189, 248, 0.3)',
                  }}
                >
                  <Globe size={12} /> {patient.preferred_language}
                </span>
              )}
              {patient.patient_id.includes('P001') && (
                <span className="badge badge-verified" style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <Sparkles size={12} /> Primary Demo Story
                </span>
              )}
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '18px', fontSize: '0.86rem', color: 'var(--text-secondary)' }}>
              <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                <Calendar size={15} color="#38bdf8" /> DOB: {patient.date_of_birth} ({patient.gender})
              </span>
              {patient.contact_phone && (
                <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Phone size={15} color="#34d399" /> {patient.contact_phone}
                </span>
              )}
              {patient.contact_email && (
                <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Mail size={15} color="#c084fc" /> {patient.contact_email}
                </span>
              )}
              {patient.address && (
                <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <MapPin size={15} color="#fbbf24" /> {patient.address}
                </span>
              )}
            </div>
          </div>

          {/* Quick Action Navigation */}
          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <Link to={`/upload?patientId=${patient.id}`} className="btn btn-secondary btn-sm">
              <FileText size={15} /> Upload Document
            </Link>
            <Link to={`/timeline/${patient.id}`} className="btn btn-primary btn-sm">
              <Clock size={15} /> Timeline
            </Link>
            <Link to={`/lab-trends/${patient.id}`} className="btn btn-secondary btn-sm">
              <LineChart size={15} /> Lab Trends
            </Link>
            <Link to={`/insurance/${patient.id}`} className="btn btn-secondary btn-sm">
              <Shield size={15} /> Insurance
            </Link>
            <Link to={`/fhir-export/${patient.id}`} className="btn btn-secondary btn-sm">
              <Share2 size={15} /> FHIR R4
            </Link>
          </div>
        </div>
      </div>

      {/* 2. Critical Safety Alerts Banner */}
      {alerts && alerts.length > 0 && (
        <div
          style={{
            padding: '14px 18px',
            borderRadius: 'var(--radius-md)',
            background: 'rgba(239, 68, 68, 0.12)',
            border: '1px solid rgba(239, 68, 68, 0.4)',
            display: 'flex',
            alignItems: 'flex-start',
            gap: '12px',
          }}
        >
          <ShieldAlert size={22} color="#ef4444" style={{ flexShrink: 0, marginTop: '2px' }} />
          <div>
            <div style={{ fontWeight: '700', color: '#f87171', fontSize: '0.92rem', marginBottom: '4px' }}>
              CRITICAL CLINICAL ALERTS & PRECAUTIONS
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
              {alerts.map((alt, idx) => (
                <span
                  key={idx}
                  style={{
                    padding: '3px 8px',
                    borderRadius: '4px',
                    background: 'rgba(239, 68, 68, 0.25)',
                    color: '#fee2e2',
                    fontSize: '0.82rem',
                    fontWeight: '600',
                    border: '1px solid rgba(239, 68, 68, 0.5)',
                  }}
                >
                  ⚠ {alt}
                </span>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* 3. Vital Signs & Baseline Clinical Measurements */}
      {Object.keys(vitals).length > 0 && (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <HeartPulse size={18} color="#f43f5e" />
              Vital Signs & Baseline Clinical Measurements
            </h3>
            {vitals.last_recorded && (
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                Recorded: {vitals.last_recorded}
              </span>
            )}
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
              gap: '14px',
            }}
          >
            {vitals.blood_pressure && (
              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.25)', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Heart size={14} color="#f43f5e" /> Blood Pressure
                </div>
                <div style={{ fontSize: '1.25rem', fontWeight: '800', color: '#fff', marginTop: '4px' }}>
                  {vitals.blood_pressure}
                </div>
              </div>
            )}

            {vitals.heart_rate && (
              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.25)', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Activity size={14} color="#34d399" /> Heart Rate
                </div>
                <div style={{ fontSize: '1.25rem', fontWeight: '800', color: '#fff', marginTop: '4px' }}>
                  {vitals.heart_rate}
                </div>
              </div>
            )}

            {vitals.oxygen_saturation && (
              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.25)', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Wind size={14} color="#38bdf8" /> SpO2 Oxygen
                </div>
                <div style={{ fontSize: '1.25rem', fontWeight: '800', color: '#fff', marginTop: '4px' }}>
                  {vitals.oxygen_saturation}
                </div>
              </div>
            )}

            {vitals.temperature && (
              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.25)', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Thermometer size={14} color="#fbbf24" /> Temperature
                </div>
                <div style={{ fontSize: '1.25rem', fontWeight: '800', color: '#fff', marginTop: '4px' }}>
                  {vitals.temperature}
                </div>
              </div>
            )}

            {vitals.bmi && (
              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.25)', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Scale size={14} color="#c084fc" /> BMI & Weight
                </div>
                <div style={{ fontSize: '1.15rem', fontWeight: '800', color: '#fff', marginTop: '4px' }}>
                  {vitals.bmi}
                </div>
                {vitals.height && vitals.weight && (
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    {vitals.height} | {vitals.weight}
                  </div>
                )}
              </div>
            )}

            {vitals.fasting_glucose && (
              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.25)', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Droplet size={14} color="#f97316" /> Fasting Glucose
                </div>
                <div style={{ fontSize: '1.25rem', fontWeight: '800', color: '#fff', marginTop: '4px' }}>
                  {vitals.fasting_glucose}
                </div>
                {vitals.hba1c && (
                  <div style={{ fontSize: '0.75rem', color: '#f97316', fontWeight: '600' }}>
                    HbA1c: {vitals.hba1c}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* 4. Grid: Clinical Profile & Medical History */}
      <div className="grid-2">
        {/* Active Conditions & Diagnoses */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Stethoscope size={18} color="#38bdf8" />
              Active Diagnoses & Chronic Conditions ({conditions.length})
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {conditions.map((c) => (
              <div
                key={c.id}
                style={{
                  padding: '12px 14px',
                  background: 'rgba(0,0,0,0.22)',
                  borderRadius: 'var(--radius-md)',
                  border: '1px solid var(--border-subtle)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                  <span style={{ fontWeight: '700', color: '#fff', fontSize: '0.94rem' }}>{c.condition_name}</span>
                  <span className="badge badge-verified">{c.clinical_status}</span>
                </div>
                <div style={{ display: 'flex', gap: '10px', fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
                  {c.icd10_code && <span>ICD-10: <strong style={{ color: '#38bdf8' }}>{c.icd10_code}</strong></span>}
                  {c.snomed_code && <span>SNOMED: <strong style={{ color: '#a78bfa' }}>{c.snomed_code}</strong></span>}
                  {c.onset_date && <span>Onset: {c.onset_date}</span>}
                </div>
              </div>
            ))}
            {conditions.length === 0 && (
              <div style={{ textAlign: 'center', padding: '16px', color: 'var(--text-muted)' }}>
                No active conditions recorded.
              </div>
            )}
          </div>
        </div>

        {/* Allergies & Adverse Reactions */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <AlertTriangle size={18} color="#ef4444" />
              Allergies & Adverse Drug Reactions ({allergies.length})
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {allergies.map((a, idx) => (
              <div
                key={idx}
                style={{
                  padding: '12px 14px',
                  background: 'rgba(239, 68, 68, 0.08)',
                  borderRadius: 'var(--radius-md)',
                  border: '1px solid rgba(239, 68, 68, 0.25)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                  <span style={{ fontWeight: '700', color: '#fca5a5', fontSize: '0.94rem' }}>{a.substance}</span>
                  <span
                    style={{
                      padding: '2px 8px',
                      borderRadius: '4px',
                      fontSize: '0.74rem',
                      fontWeight: '700',
                      background: 'rgba(239, 68, 68, 0.25)',
                      color: '#fee2e2',
                    }}
                  >
                    {a.severity || 'Severe'}
                  </span>
                </div>
                <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                  <strong>Reaction:</strong> {a.reaction || 'Anaphylaxis / Dermatitis'}
                </div>
                <div style={{ fontSize: '0.74rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                  Verification: {a.verification_status || 'Confirmed'}
                </div>
              </div>
            ))}
            {allergies.length === 0 && (
              <div style={{ textAlign: 'center', padding: '16px', color: 'var(--text-muted)' }}>
                No known drug allergies (NKDA).
              </div>
            )}
          </div>
        </div>
      </div>

      {/* 5. Grid: Past History, Immunizations, Family & Social */}
      <div className="grid-2">
        {/* Past Medical History & Previous Procedures */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <History size={18} color="#a855f7" />
              Past Medical & Surgical History
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {pmh.map((p, idx) => (
              <div
                key={idx}
                style={{
                  padding: '10px 14px',
                  background: 'rgba(0,0,0,0.22)',
                  borderRadius: 'var(--radius-md)',
                  border: '1px solid var(--border-subtle)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontWeight: '700', color: '#fff', fontSize: '0.9rem' }}>{p.condition}</span>
                  {p.diagnosed_year && (
                    <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Year: {p.diagnosed_year}</span>
                  )}
                </div>
                {p.notes && <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '4px' }}>{p.notes}</div>}
              </div>
            ))}

            {procedures.map((pr) => (
              <div
                key={pr.id}
                style={{
                  padding: '10px 14px',
                  background: 'rgba(0,0,0,0.22)',
                  borderRadius: 'var(--radius-md)',
                  border: '1px solid var(--border-subtle)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontWeight: '700', color: '#fff', fontSize: '0.9rem' }}>{pr.procedure_name}</span>
                  <span className="badge badge-verified">Performed</span>
                </div>
                {pr.outcome && (
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                    Outcome: {pr.outcome}
                  </div>
                )}
              </div>
            ))}

            {pmh.length === 0 && procedures.length === 0 && (
              <div style={{ textAlign: 'center', padding: '16px', color: 'var(--text-muted)' }}>
                No past medical history recorded.
              </div>
            )}
          </div>
        </div>

        {/* Immunizations & Family/Social History */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Syringe size={18} color="#10b981" />
              Immunizations & Familial Profile
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {/* Immunizations */}
            {immunizations.length > 0 && (
              <div>
                <div style={{ fontSize: '0.82rem', fontWeight: '700', color: '#34d399', marginBottom: '6px' }}>
                  IMMUNIZATION RECORDS
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  {immunizations.map((imm, idx) => (
                    <div
                      key={idx}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        padding: '8px 12px',
                        background: 'rgba(0,0,0,0.2)',
                        borderRadius: '6px',
                        fontSize: '0.82rem',
                      }}
                    >
                      <span style={{ color: '#fff', fontWeight: '600' }}>{imm.vaccine_name}</span>
                      <span style={{ color: 'var(--text-muted)' }}>{imm.administered_date}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Family History */}
            {familyHistory.length > 0 && (
              <div>
                <div style={{ fontSize: '0.82rem', fontWeight: '700', color: '#a78bfa', marginBottom: '6px' }}>
                  FAMILY MEDICAL HISTORY
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  {familyHistory.map((fh, idx) => (
                    <div
                      key={idx}
                      style={{
                        padding: '8px 12px',
                        background: 'rgba(0,0,0,0.2)',
                        borderRadius: '6px',
                        fontSize: '0.82rem',
                        display: 'flex',
                        justifyContent: 'space-between',
                      }}
                    >
                      <span>
                        <strong style={{ color: '#c084fc' }}>{fh.relationship}:</strong> {fh.condition}
                      </span>
                      {fh.status && <span style={{ color: 'var(--text-muted)', fontSize: '0.76rem' }}>({fh.status})</span>}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Social History */}
            {socialHistory && Object.keys(socialHistory).length > 0 && (
              <div style={{ padding: '10px 12px', background: 'rgba(0,0,0,0.25)', borderRadius: '6px', fontSize: '0.82rem' }}>
                <div style={{ fontWeight: '700', color: '#38bdf8', marginBottom: '4px' }}>SOCIAL HISTORY & LIFESTYLE</div>
                {socialHistory.smoking_status && (
                  <div><strong>Tobacco:</strong> {socialHistory.smoking_status}</div>
                )}
                {socialHistory.alcohol_use && (
                  <div><strong>Alcohol:</strong> {socialHistory.alcohol_use}</div>
                )}
                {socialHistory.occupation && (
                  <div><strong>Occupation:</strong> {socialHistory.occupation}</div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* 6. Grid: Care Team & Emergency Info + Insurance */}
      <div className="grid-2">
        {/* Care Team & Emergency Contact */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <UserCheck size={18} color="#0ea5e9" />
              Care Team & Emergency Contact
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div style={{ padding: '12px', background: 'rgba(0,0,0,0.22)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
              <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>PRIMARY ATTENDING PHYSICIAN</div>
              <div style={{ fontSize: '1rem', fontWeight: '700', color: '#fff', marginTop: '2px' }}>
                {patient.primary_physician || 'Dr. Marcus Brody, MD'}
              </div>
              <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                {patient.care_facility || 'Metropolitan General Hospital & Health Network'}
              </div>
            </div>

            {patient.next_followup_date && (
              <div style={{ padding: '10px 12px', background: 'rgba(14, 165, 233, 0.1)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(14, 165, 233, 0.3)' }}>
                <div style={{ fontSize: '0.76rem', color: '#38bdf8', fontWeight: '700' }}>NEXT FOLLOW-UP APPOINTMENT</div>
                <div style={{ fontSize: '0.88rem', color: '#fff', fontWeight: '600', marginTop: '2px' }}>
                  {patient.next_followup_date}
                </div>
              </div>
            )}

            <div style={{ padding: '12px', background: 'rgba(0,0,0,0.22)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
              <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>DESIGNATED EMERGENCY CONTACT</div>
              <div style={{ fontSize: '0.96rem', fontWeight: '700', color: '#fff', marginTop: '2px' }}>
                {patient.emergency_contact_name || 'Robert Vance'}{' '}
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  ({patient.emergency_contact_relationship || 'Spouse'})
                </span>
              </div>
              <div style={{ fontSize: '0.84rem', color: '#34d399', marginTop: '2px' }}>
                {patient.emergency_contact_phone || '+1 (555) 234-5679'}
              </div>
            </div>
          </div>
        </div>

        {/* Insurance & Coverage */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Shield size={18} color="#34d399" />
              Insurance & Health Plan Coverage
            </h3>
            <Link to={`/insurance/${patient.id}`} style={{ color: '#34d399', fontSize: '0.82rem', textDecoration: 'none' }}>
              View Claims &rarr;
            </Link>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div style={{ padding: '14px', background: 'rgba(0,0,0,0.22)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '1rem', fontWeight: '800', color: '#fff' }}>
                  BlueCross BlueShield Comprehensive Health
                </span>
                <span className="badge badge-verified">Active</span>
              </div>
              <div style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '6px' }}>
                <strong>Policy Number:</strong> BCBS-994821 | <strong>Group:</strong> GRP-7822
              </div>
              <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                Plan Type: Preferred Provider Organization (PPO) | Valid through 2026-12-31
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 7. Grid: Medications & Lab Observations */}
      <div className="grid-2">
        {/* Active Medications */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Pill size={18} color="#34d399" />
              Active Prescriptions & Medications ({meds.length})
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {meds.map((m) => (
              <div
                key={m.id}
                style={{
                  padding: '12px 16px',
                  background: 'rgba(0,0,0,0.25)',
                  borderRadius: 'var(--radius-md)',
                  border: '1px solid var(--border-subtle)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                  <span style={{ fontWeight: '700', color: '#fff', fontSize: '0.95rem' }}>{m.drug_name}</span>
                  <span className="badge badge-verified">{m.status}</span>
                </div>
                <div style={{ fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
                  <strong>Dosage:</strong> {m.dosage} | <strong>Frequency:</strong> {m.frequency || 'N/A'}
                </div>
                {m.instructions && (
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                    Instructions: {m.instructions}
                  </div>
                )}
              </div>
            ))}
            {meds.length === 0 && (
              <div style={{ textAlign: 'center', padding: '20px', color: 'var(--text-muted)' }}>
                No active medications.
              </div>
            )}
          </div>
        </div>

        {/* Latest Lab Observations */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Activity size={18} color="#06b6d4" />
              Recent Laboratory Observations ({obs.length})
            </h3>
            <Link to={`/lab-trends/${patient.id}`} style={{ color: '#06b6d4', fontSize: '0.82rem', textDecoration: 'none' }}>
              View Trends &rarr;
            </Link>
          </div>

          <table className="data-table">
            <thead>
              <tr>
                <th>Test / LOINC</th>
                <th>Result</th>
                <th>Reference</th>
                <th>Flag</th>
              </tr>
            </thead>
            <tbody>
              {obs.slice(0, 6).map((o) => (
                <tr key={o.id}>
                  <td>
                    <div style={{ fontWeight: '600', color: '#fff' }}>{o.test_name}</div>
                    <div style={{ fontSize: '0.72rem', color: '#38bdf8', fontFamily: 'var(--font-mono)' }}>
                      LOINC: {o.loinc_code || 'Unmapped'}
                    </div>
                  </td>
                  <td>
                    <strong>{o.result_value}</strong> {o.units}
                  </td>
                  <td style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{o.reference_range || 'N/A'}</td>
                  <td>
                    <span
                      style={{
                        padding: '2px 6px',
                        borderRadius: '4px',
                        fontSize: '0.72rem',
                        fontWeight: '700',
                        background: o.abnormal_flag === 'High' ? 'rgba(244,63,94,0.2)' : 'rgba(16,185,129,0.2)',
                        color: o.abnormal_flag === 'High' ? '#fb7185' : '#34d399',
                      }}
                    >
                      {o.abnormal_flag || 'Normal'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

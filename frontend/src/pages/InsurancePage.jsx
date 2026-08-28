import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  Shield,
  FileText,
  DollarSign,
  ArrowLeft,
  Loader2,
  Calendar,
  AlertCircle,
  ExternalLink,
  User,
  Clock,
  LineChart,
  Share2,
} from 'lucide-react';
import { getPatientInsurance, getPatients } from '../services/api';

export default function InsurancePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [patients, setPatients] = useState([]);
  const [activePatientId, setActivePatientId] = useState(id || '');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadPatientsAndInsurance = async () => {
      try {
        const pList = await getPatients();
        setPatients(pList);
        const targetId = id || (pList.length > 0 ? String(pList[0].id) : '');
        setActivePatientId(targetId);

        if (targetId) {
          const res = await getPatientInsurance(targetId);
          setData(res);
        }
      } catch (err) {
        console.error('Failed to load insurance evidence or patients', err);
      } finally {
        setLoading(false);
      }
    };
    loadPatientsAndInsurance();
  }, [id]);

  const handlePatientSwitch = (newId) => {
    setActivePatientId(newId);
    navigate(`/insurance/${newId}`);
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
        <Loader2 size={32} className="animate-spin" color="#0ea5e9" />
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      {/* Patient Switcher Bar */}
      <div className="card" style={{ padding: '14px 20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <User size={18} color="#38bdf8" />
          <span style={{ fontWeight: '700', fontSize: '0.9rem', color: '#fff' }}>Patient Insurance Record:</span>
          <select
            className="form-input"
            value={activePatientId}
            onChange={(e) => handlePatientSwitch(e.target.value)}
            style={{ width: 'auto', minWidth: '240px', padding: '6px 12px' }}
          >
            {patients.map((p) => (
              <option key={p.id} value={p.id}>
                {p.full_name} — {p.patient_id} ({p.gender})
              </option>
            ))}
          </select>
        </div>

        <div style={{ display: 'flex', gap: '8px' }}>
          <Link to={`/patients/${activePatientId}`} className="btn btn-secondary btn-sm">
            <ArrowLeft size={14} /> View Chart
          </Link>
          <Link to={`/timeline/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Clock size={14} /> Timeline
          </Link>
          <Link to={`/fhir-export/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Share2 size={14} /> FHIR R4
          </Link>
        </div>
      </div>

      {!data ? (
        <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
          <Shield size={36} color="#10b981" style={{ margin: '0 auto 12px auto' }} />
          <h3>No Insurance Package Found</h3>
          <p style={{ color: 'var(--text-muted)' }}>No insurance coverage records recorded for this patient.</p>
        </div>
      ) : (
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Shield size={22} color="#10b981" />
                Insurance Claim Evidence & Clinical Justification Package
              </h3>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                Organized recorded clinical evidence for <strong>{data.patient_name}</strong> (MRN: {data.mrn})
              </p>
            </div>
          </div>

          {/* Coverage Card */}
          {data.active_coverage && (
            <div
              style={{
                padding: '16px 20px',
                background: 'rgba(16, 185, 129, 0.08)',
                border: '1px solid rgba(16, 185, 129, 0.3)',
                borderRadius: 'var(--radius-lg)',
                marginBottom: '20px',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
                <div>
                  <span className="badge badge-verified" style={{ marginBottom: '6px' }}>Active Policy</span>
                  <h4 style={{ fontSize: '1.2rem', fontWeight: '800', color: '#fff' }}>
                    {data.active_coverage.payer_name}
                  </h4>
                  <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                    Policy #: <strong>{data.active_coverage.policy_number}</strong> | Group #: <strong>{data.active_coverage.group_number || 'N/A'}</strong> | Type: {data.active_coverage.coverage_type}
                  </div>
                </div>
                <div style={{ textAlign: 'right', fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                  Valid: {data.active_coverage.valid_from} to {data.active_coverage.valid_to || 'Active'}
                </div>
              </div>
            </div>
          )}

          {/* Claim Package Grid */}
          <div className="grid-2">
            {/* Hospitalization Episodes & Procedures */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div className="card" style={{ background: 'rgba(0,0,0,0.2)' }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: '700', color: '#fff', marginBottom: '12px' }}>
                  Hospitalization & Clinical Encounters ({data.hospitalization_episodes?.length || 0})
                </h4>
                {data.hospitalization_episodes && data.hospitalization_episodes.length > 0 ? (
                  data.hospitalization_episodes.map((ep, idx) => (
                    <div
                      key={idx}
                      style={{
                        padding: '12px',
                        background: 'rgba(0,0,0,0.2)',
                        borderRadius: 'var(--radius-md)',
                        border: '1px solid var(--border-subtle)',
                        marginBottom: '8px',
                      }}
                    >
                      <div style={{ fontWeight: '700', fontSize: '0.9rem', color: '#fff' }}>
                        {ep.admission_reason || 'Inpatient / Outpatient Consultation'}
                      </div>
                      <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                        Admitted: {new Date(ep.admission_date).toLocaleDateString()} | Discharge: {new Date(ep.discharge_date).toLocaleDateString()}
                      </div>
                      <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                        Facility: {ep.facility_name} | Provider: {ep.attending_physician}
                      </div>
                    </div>
                  ))
                ) : (
                  <div style={{ color: 'var(--text-muted)', fontSize: '0.84rem' }}>No inpatient episodes recorded.</div>
                )}
              </div>

              {/* Supported Diagnoses with ICD-10 */}
              <div className="card" style={{ background: 'rgba(0,0,0,0.2)' }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: '700', color: '#fff', marginBottom: '12px' }}>
                  Covered Diagnostic Codes (ICD-10-CM)
                </h4>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  {data.supported_diagnoses && data.supported_diagnoses.map((diag, idx) => (
                    <div
                      key={idx}
                      style={{
                        padding: '10px 12px',
                        background: 'rgba(0,0,0,0.2)',
                        borderRadius: 'var(--radius-md)',
                        border: '1px solid var(--border-subtle)',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                      }}
                    >
                      <span style={{ fontSize: '0.88rem', fontWeight: '600', color: '#fff' }}>
                        {diag.condition_name}
                      </span>
                      <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#38bdf8', background: 'rgba(14, 165, 233, 0.15)', padding: '2px 8px', borderRadius: '4px' }}>
                        {diag.icd10_code || 'ICD-10 Verified'}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Itemized Claim Lines */}
            <div className="card" style={{ background: 'rgba(0,0,0,0.2)' }}>
              <h4 style={{ fontSize: '0.95rem', fontWeight: '700', color: '#fff', marginBottom: '12px' }}>
                Itemized Evidence & Claim Lines
              </h4>

              {data.claim_items && data.claim_items.length > 0 ? (
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Service / Item</th>
                      <th>Category</th>
                      <th>Ref Date</th>
                      <th>Est. Amount</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.claim_items.map((item, idx) => (
                      <tr key={idx}>
                        <td>
                          <div style={{ fontWeight: '600', color: '#fff' }}>{item.description}</div>
                          {item.dosage && (
                            <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{item.dosage}</div>
                          )}
                        </td>
                        <td>
                          <span className="badge badge-stored">{item.category}</span>
                        </td>
                        <td style={{ fontSize: '0.78rem' }}>{item.service_date}</td>
                        <td style={{ fontWeight: '700', color: '#34d399' }}>
                          ${item.estimated_charge?.toFixed(2) || '0.00'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <div style={{ color: 'var(--text-muted)', fontSize: '0.84rem' }}>No itemized claim lines detected.</div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

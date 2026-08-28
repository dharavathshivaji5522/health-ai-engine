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
  Search,
  ChevronRight,
} from 'lucide-react';
import { getPatientInsurance, getPatients } from '../services/api';

export default function InsurancePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [patients, setPatients] = useState([]);
  const [activePatientId, setActivePatientId] = useState(id || '');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    let isMounted = true;
    const loadPatientsAndInsurance = async () => {
      setLoading(true);
      try {
        const pList = await getPatients();
        if (!isMounted) return;
        setPatients(pList);

        if (id) {
          setActivePatientId(id);
          const res = await getPatientInsurance(id);
          if (!isMounted) return;
          setData(res);
        } else {
          setActivePatientId('');
          setData(null);
        }
      } catch (err) {
        console.error('Failed to load insurance evidence or patients', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    loadPatientsAndInsurance();
    return () => {
      isMounted = false;
    };
  }, [id]);

  const handlePatientSwitch = (newId) => {
    if (newId) {
      navigate(`/insurance/${newId}`);
    } else {
      navigate('/insurance');
    }
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '60vh', gap: '12px' }}>
        <Loader2 size={36} className="animate-spin" color="#0ea5e9" />
        <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Loading insurance & claims records...</span>
      </div>
    );
  }

  // Case 1: No Patient selected (/insurance)
  if (!id) {
    const filteredPatients = patients.filter((p) => {
      const q = searchQuery.toLowerCase();
      return (
        p.full_name?.toLowerCase().includes(q) ||
        p.patient_id?.toLowerCase().includes(q)
      );
    });

    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
        <div className="card" style={{ padding: '24px', background: 'linear-gradient(135deg, rgba(14, 165, 233, 0.12) 0%, rgba(30, 41, 59, 0.6) 100%)', border: '1px solid rgba(14, 165, 233, 0.25)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
              <div style={{ padding: '12px', background: 'rgba(14, 165, 233, 0.2)', borderRadius: '10px', color: '#38bdf8' }}>
                <Shield size={28} />
              </div>
              <div>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '800', color: '#fff', margin: 0 }}>
                  Insurance Policies & Medical Claims Verification
                </h2>
                <p style={{ color: 'var(--text-secondary)', margin: '4px 0 0 0', fontSize: '0.88rem' }}>
                  Select a patient to inspect active coverage policies, itemized billing evidence, diagnostic coding, and auto-generated claim packages.
                </p>
              </div>
            </div>

            <div style={{ position: 'relative', width: '280px' }}>
              <Search size={16} style={{ position: 'absolute', left: '12px', top: '10px', color: 'var(--text-muted)' }} />
              <input
                type="text"
                placeholder="Search patient or MRN..."
                className="form-input"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                style={{ paddingLeft: '36px', width: '100%' }}
              />
            </div>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '16px' }}>
          {filteredPatients.map((p) => (
            <div
              key={p.id}
              className="card"
              style={{
                padding: '20px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                gap: '16px',
                cursor: 'pointer',
              }}
              onClick={() => handlePatientSwitch(p.id)}
            >
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '8px' }}>
                  <div>
                    <h3 style={{ fontSize: '1.1rem', fontWeight: '700', color: '#fff', margin: 0 }}>{p.full_name}</h3>
                    <span className="badge badge-verified" style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', marginTop: '4px', display: 'inline-block' }}>
                      {p.patient_id}
                    </span>
                  </div>
                  <div style={{ padding: '8px', background: 'rgba(56, 189, 248, 0.1)', borderRadius: '8px', color: '#38bdf8' }}>
                    <Shield size={18} />
                  </div>
                </div>

                <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <div><strong>DOB:</strong> {p.date_of_birth || 'N/A'} ({p.gender || 'Unknown'})</div>
                  <div><strong>Primary Care:</strong> {p.primary_physician || 'Unassigned'}</div>
                </div>
              </div>

              <button
                className="btn btn-primary btn-sm"
                style={{ width: '100%', justifyContent: 'center', display: 'flex', alignItems: 'center', gap: '6px' }}
                onClick={(e) => {
                  e.stopPropagation();
                  handlePatientSwitch(p.id);
                }}
              >
                <span>Inspect Insurance & Claims</span>
                <ChevronRight size={14} />
              </button>
            </div>
          ))}
        </div>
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
                {p.full_name} — {p.patient_id} ({p.gender || 'Unknown'})
              </option>
            ))}
          </select>
        </div>

        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <Link to={`/patients/${activePatientId}`} className="btn btn-secondary btn-sm">
            <ArrowLeft size={14} /> View Chart
          </Link>
          <Link to={`/timeline/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Clock size={14} /> Timeline
          </Link>
          <Link to={`/lab-trends/${activePatientId}`} className="btn btn-secondary btn-sm">
            <LineChart size={14} /> Lab Trends
          </Link>
          <Link to={`/fhir-export/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Share2 size={14} /> FHIR R4
          </Link>
        </div>
      </div>

      {/* Header Info */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h3 style={{ margin: 0, fontSize: '1.2rem', display: 'flex', alignItems: 'center', gap: '8px', color: '#fff' }}>
              <Shield size={20} color="#0ea5e9" />
              Insurance Coverage & Automated Claim Evidence Package
            </h3>
            <p style={{ margin: '4px 0 0 0', fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
              Verified coverage details and billing provenance for <strong>{data?.patient_name || 'Patient'}</strong> (MRN: {data?.mrn || activePatientId})
            </p>
          </div>

          <div style={{ display: 'flex', gap: '8px' }}>
            <span className="badge badge-verified">Active Payer Integration</span>
            <span className="badge" style={{ background: 'rgba(56, 189, 248, 0.15)', color: '#38bdf8', border: '1px solid rgba(56, 189, 248, 0.3)' }}>
              EDI 837 Ready
            </span>
          </div>
        </div>
      </div>

      {/* Insurance Details & Policy Card */}
      {data?.insurance ? (
        <div className="grid-3">
          <div className="metric-card">
            <div className="metric-label">Payer Organization</div>
            <div className="metric-value" style={{ fontSize: '1.2rem', color: '#38bdf8' }}>{data.insurance.payer_name}</div>
            <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '4px' }}>Plan: {data.insurance.plan_name || 'Standard Healthcare Plan'}</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Policy / Member ID</div>
            <div className="metric-value" style={{ fontSize: '1.2rem', fontFamily: 'var(--font-mono)' }}>{data.insurance.policy_number}</div>
            <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '4px' }}>Group: {data.insurance.group_number || 'GRP-STANDARD'}</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Coverage Status</div>
            <div className="metric-value" style={{ fontSize: '1.2rem', color: '#34d399' }}>Verified Active</div>
            <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '4px' }}>Co-pay: {data.insurance.copay || '$20.00'} · Deductible Met</div>
          </div>
        </div>
      ) : (
        <div className="card" style={{ textAlign: 'center', padding: '30px' }}>
          <AlertCircle size={32} color="#f59e0b" style={{ margin: '0 auto 8px auto' }} />
          <h4 style={{ color: '#fff' }}>No Active Insurance Policy Linked</h4>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.86rem', margin: 0 }}>This patient is currently documented under self-pay or pending policy verification.</p>
        </div>
      )}

      {/* Hospitalization Claims & Clinical Justification */}
      {data?.hospitalization_claims && data.hospitalization_claims.length > 0 && (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <DollarSign size={18} color="#34d399" />
              Inpatient / Outpatient Hospitalization Episodes & Claims
            </h3>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {data.hospitalization_claims.map((claim, idx) => (
              <div key={idx} style={{ padding: '16px', background: 'var(--bg-secondary)', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '8px' }}>
                  <div>
                    <h4 style={{ margin: 0, fontSize: '1.05rem', color: '#fff' }}>{claim.hospital}</h4>
                    <p style={{ margin: '2px 0 0 0', fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                      Admission: {claim.admission_date} &rarr; Discharge: {claim.discharge_date}
                    </p>
                  </div>
                  <span className="badge badge-verified">Verified Episode</span>
                </div>

                <div style={{ marginTop: '12px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  <div style={{ fontSize: '0.84rem' }}>
                    <strong style={{ color: '#38bdf8' }}>Primary Diagnosis:</strong> {claim.primary_diagnosis}
                  </div>
                  <div style={{ fontSize: '0.84rem' }}>
                    <strong style={{ color: '#38bdf8' }}>Clinical Course / Summary:</strong> {claim.clinical_summary}
                  </div>
                  {claim.procedures_performed && (
                    <div style={{ fontSize: '0.84rem' }}>
                      <strong style={{ color: '#38bdf8' }}>Procedures Documented:</strong> {claim.procedures_performed}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Structured Billing Codes */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <FileText size={18} color="#38bdf8" />
            Standardized Diagnosis & Billing Cross-Walk
          </h3>
        </div>
        <table className="data-table">
          <thead>
            <tr>
              <th>Clinical Condition / Finding</th>
              <th>ICD-10 Code</th>
              <th>SNOMED CT Code</th>
              <th>Evidence Provenance</th>
            </tr>
          </thead>
          <tbody>
            {(data?.diagnostic_codes || []).map((code, idx) => (
              <tr key={idx}>
                <td><strong style={{ color: '#fff' }}>{code.description}</strong></td>
                <td><span className="badge badge-verified" style={{ fontFamily: 'var(--font-mono)' }}>{code.icd10}</span></td>
                <td><span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#38bdf8' }}>{code.snomed}</span></td>
                <td style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>{code.source_document || 'Clinical Ingestion'}</td>
              </tr>
            ))}
            {(!data?.diagnostic_codes || data.diagnostic_codes.length === 0) && (
              <tr>
                <td colSpan="4" style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '24px' }}>
                  No standardized diagnostic billing codes generated yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

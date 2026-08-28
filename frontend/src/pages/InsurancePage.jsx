import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  Shield,
  FileText,
  DollarSign,
  ArrowLeft,
  Loader2,
  Calendar,
  AlertCircle,
  ExternalLink,
} from 'lucide-react';
import { getPatientInsurance } from '../services/api';

export default function InsurancePage() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadInsurance = async () => {
      try {
        const res = await getPatientInsurance(id);
        setData(res);
      } catch (err) {
        console.error('Failed to load insurance evidence', err);
      } finally {
        setLoading(false);
      }
    };
    loadInsurance();
  }, [id]);

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
        <Loader2 size={32} className="animate-spin" color="#0ea5e9" />
      </div>
    );
  }

  if (!data) {
    return <div className="card">Insurance package not found.</div>;
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="card">
        <div className="card-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
            <Link to={`/patients/${id}`} className="btn btn-secondary btn-sm">
              <ArrowLeft size={16} /> Patient Chart
            </Link>
            <div>
              <h3 className="card-title">
                <Shield size={22} color="#10b981" />
                Insurance Claim Evidence & Clinical Justification Package
              </h3>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                Organized recorded clinical evidence for <strong>{data.patient_name}</strong> (MRN: {data.mrn})
              </p>
            </div>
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
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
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
                Valid: {data.active_coverage.valid_from} to {data.active_coverage.valid_to}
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
                Hospitalization & Clinical Encounters ({data.hospitalization_episodes.length})
              </h4>
              {data.hospitalization_episodes.map((h, idx) => (
                <div key={idx} style={{ padding: '10px 14px', background: 'rgba(255,255,255,0.03)', borderRadius: 'var(--radius-md)', marginBottom: '8px' }}>
                  <div style={{ fontWeight: '700', color: '#38bdf8' }}>{h.facility}</div>
                  <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                    Admission Date: {new Date(h.admission_date).toLocaleString()}
                  </div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                    Reason: {h.reason}
                  </div>
                </div>
              ))}
            </div>

            <div className="card" style={{ background: 'rgba(0,0,0,0.2)' }}>
              <h4 style={{ fontSize: '0.95rem', fontWeight: '700', color: '#fff', marginBottom: '12px' }}>
                Documented Diagnoses & ICD-10 Coding
              </h4>
              {data.recorded_diagnoses.map((d, idx) => (
                <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                  <span style={{ fontWeight: '600' }}>{d.name}</span>
                  <span style={{ fontFamily: 'var(--font-mono)', color: '#38bdf8', fontSize: '0.82rem' }}>
                    ICD-10: {d.icd10 || 'Uncoded'}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Itemized Claims & Source Provenance Documents */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div className="card" style={{ background: 'rgba(0,0,0,0.2)' }}>
              <h4 style={{ fontSize: '0.95rem', fontWeight: '700', color: '#fff', marginBottom: '12px' }}>
                Claim Summary Breakdown
              </h4>
              {data.claims.map((c) => (
                <div key={c.id} style={{ padding: '14px', background: 'rgba(255,255,255,0.03)', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                    <span style={{ fontWeight: '800', color: '#34d399', fontSize: '1.1rem' }}>
                      Claim #{c.claim_number}
                    </span>
                    <span className="badge badge-verified">{c.status}</span>
                  </div>
                  <div style={{ fontSize: '1.25rem', fontWeight: '800', color: '#fff', marginBottom: '8px' }}>
                    ${c.total_amount.toFixed(2)} {c.currency}
                  </div>
                  {c.claim_breakdown && (
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                      Room & Board: ${c.claim_breakdown.room_and_board || '0'} | Diagnostics: ${c.claim_breakdown.diagnostic_tests || '0'} | Pharmacy: ${c.claim_breakdown.pharmacy_charges || '0'}
                    </div>
                  )}
                </div>
              ))}
            </div>

            <div className="card" style={{ background: 'rgba(0,0,0,0.2)' }}>
              <h4 style={{ fontSize: '0.95rem', fontWeight: '700', color: '#fff', marginBottom: '12px' }}>
                Supporting Clinical Source Documents ({data.source_documents.length})
              </h4>
              {data.source_documents.map((sd) => (
                <div key={sd.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '8px 0', borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <FileText size={14} color="#38bdf8" />
                    <span style={{ fontSize: '0.88rem' }}>{sd.filename}</span>
                  </div>
                  <Link to={`/documents/${sd.id}`} className="btn btn-secondary btn-sm" style={{ fontSize: '0.72rem', padding: '2px 8px' }}>
                    Inspect <ExternalLink size={10} />
                  </Link>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

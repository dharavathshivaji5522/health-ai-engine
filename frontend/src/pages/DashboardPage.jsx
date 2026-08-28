import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  FileText,
  CheckCircle2,
  AlertTriangle,
  Users,
  UserPlus,
  UploadCloud,
  ArrowRight,
  Sparkles,
  Shield,
  Activity,
  Droplet,
  Clock,
  LineChart,
  Share2,
} from 'lucide-react';
import { getDocuments, getPatients, getReviewQueue } from '../services/api';

export default function DashboardPage() {
  const [docs, setDocs] = useState([]);
  const [patients, setPatients] = useState([]);
  const [reviewQueue, setReviewQueue] = useState({ total_pending: 0, items: [] });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadDashboard = async () => {
      try {
        const [docsData, patientsData, queueData] = await Promise.all([
          getDocuments(),
          getPatients(),
          getReviewQueue(),
        ]);
        setDocs(docsData);
        setPatients(patientsData);
        setReviewQueue(queueData);
      } catch (err) {
        console.error('Failed to load dashboard', err);
      } finally {
        setLoading(false);
      }
    };
    loadDashboard();
  }, []);

  const verifiedCount = docs.filter(
    (d) => d.processing_status === 'VERIFIED' || d.processing_status === 'STORED'
  ).length;

  const totalActiveConditions = patients.reduce((acc, p) => acc + (p.active_conditions_count || 0), 0);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '28px' }}>
      {/* Top Metrics Row */}
      <div className="metrics-grid">
        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(168, 85, 247, 0.15)', color: '#c084fc' }}>
            <Users size={24} />
          </div>
          <div className="stat-info">
            <span className="stat-label">Active Patients</span>
            <span className="stat-value">{patients.length}</span>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(14, 165, 233, 0.15)', color: '#38bdf8' }}>
            <FileText size={24} />
          </div>
          <div className="stat-info">
            <span className="stat-label">Ingested Documents</span>
            <span className="stat-value">{docs.length}</span>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(16, 185, 129, 0.15)', color: '#34d399' }}>
            <CheckCircle2 size={24} />
          </div>
          <div className="stat-info">
            <span className="stat-label">Verified & Stored</span>
            <span className="stat-value">{verifiedCount}</span>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(245, 158, 11, 0.15)', color: '#fbbf24' }}>
            <AlertTriangle size={24} />
          </div>
          <div className="stat-info">
            <span className="stat-label">Pending Review</span>
            <span className="stat-value">{reviewQueue.total_pending}</span>
          </div>
        </div>
      </div>

      {/* Multi-Patient Showcase Overview */}
      <div className="card">
        <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Users size={20} color="#a855f7" />
              Patient Clinical Cohort
            </h3>
            <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Isolated longitudinal patient charts with deterministic MRN identity and full FHIR R4 backing.
            </p>
          </div>
          <div style={{ display: 'flex', gap: '10px' }}>
            <Link to="/patients/new" className="btn btn-primary btn-sm">
              <UserPlus size={15} /> + Add Patient
            </Link>
            <Link to="/patients" className="btn btn-secondary btn-sm">
              View All Patients &rarr;
            </Link>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px', marginTop: '12px' }}>
          {patients.slice(0, 3).map((p) => (
            <div
              key={p.id}
              style={{
                padding: '16px',
                background: 'rgba(0, 0, 0, 0.3)',
                borderRadius: 'var(--radius-lg)',
                border: '1px solid var(--border-subtle)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                gap: '12px',
              }}
            >
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <h4 style={{ fontWeight: '700', fontSize: '1rem', color: '#fff', display: 'flex', alignItems: 'center', gap: '6px' }}>
                      {p.full_name}
                      {p.patient_id.includes('P001') && <Sparkles size={14} color="#38bdf8" />}
                    </h4>
                    <span style={{ fontSize: '0.78rem', color: '#38bdf8', fontFamily: 'var(--font-mono)', fontWeight: '700' }}>
                      {p.patient_id}
                    </span>
                  </div>
                  {p.blood_group && (
                    <span style={{ fontSize: '0.75rem', fontWeight: '700', color: '#f87171', background: 'rgba(239,68,68,0.15)', padding: '2px 6px', borderRadius: '4px', display: 'flex', alignItems: 'center', gap: '2px' }}>
                      <Droplet size={11} /> {p.blood_group}
                    </span>
                  )}
                </div>

                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '6px' }}>
                  DOB: {p.date_of_birth} ({p.gender})
                </div>

                <div style={{ display: 'flex', gap: '8px', marginTop: '10px', flexWrap: 'wrap' }}>
                  <span className="badge badge-verified" style={{ fontSize: '0.7rem' }}>
                    {p.active_conditions_count} Conditions
                  </span>
                  <span className="badge badge-extracted" style={{ fontSize: '0.7rem' }}>
                    {p.active_medications_count} Rx
                  </span>
                  <span className="badge badge-uploaded" style={{ fontSize: '0.7rem' }}>
                    {p.total_documents_count} Docs
                  </span>
                </div>
              </div>

              <div style={{ display: 'flex', gap: '6px', paddingTop: '10px', borderTop: '1px solid rgba(255,255,255,0.06)' }}>
                <Link to={`/patients/${p.id}`} className="btn btn-primary btn-sm" style={{ flex: 1, justifyContent: 'center' }}>
                  Chart <ArrowRight size={13} />
                </Link>
                <Link to={`/timeline/${p.id}`} className="btn btn-secondary btn-sm" title="Timeline">
                  <Clock size={13} />
                </Link>
                <Link to={`/lab-trends/${p.id}`} className="btn btn-secondary btn-sm" title="Lab Analytics">
                  <LineChart size={13} />
                </Link>
                <Link to={`/fhir-export/${p.id}`} className="btn btn-secondary btn-sm" title="FHIR R4">
                  <Share2 size={13} />
                </Link>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="grid-2">
        {/* Recent Ingested Documents */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <FileText size={18} color="#38bdf8" />
              Recent Documents Ingestion
            </h3>
            <Link to="/documents" style={{ color: '#38bdf8', fontSize: '0.82rem', textDecoration: 'none' }}>
              View All &rarr;
            </Link>
          </div>

          <table className="data-table">
            <thead>
              <tr>
                <th>Document</th>
                <th>Type</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {docs.slice(0, 5).map((doc) => (
                <tr key={doc.id}>
                  <td>
                    <div style={{ fontWeight: '600', color: 'var(--text-primary)' }}>{doc.filename}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      {new Date(doc.uploaded_at).toLocaleDateString()}
                    </div>
                  </td>
                  <td>
                    <span style={{ textTransform: 'capitalize', fontSize: '0.8rem' }}>
                      {doc.document_type.replace('_', ' ')}
                    </span>
                  </td>
                  <td>
                    <span className={`badge badge-${doc.processing_status.toLowerCase()}`}>
                      {doc.processing_status}
                    </span>
                  </td>
                  <td>
                    <Link to={`/documents/${doc.id}`} className="btn btn-secondary btn-sm">
                      Inspect
                    </Link>
                  </td>
                </tr>
              ))}
              {docs.length === 0 && (
                <tr>
                  <td colSpan={4} style={{ textAlign: 'center', color: 'var(--text-muted)' }}>
                    No documents ingested yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Quick Review Queue Preview */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <CheckCircle2 size={18} color="#fbbf24" />
              Clinical Review Queue
            </h3>
            <Link to="/review-queue" style={{ color: '#fbbf24', fontSize: '0.82rem', textDecoration: 'none' }}>
              Open Queue &rarr;
            </Link>
          </div>

          {reviewQueue.items.length > 0 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {reviewQueue.items.slice(0, 4).map((item) => (
                <div
                  key={item.document_id}
                  style={{
                    padding: '12px 16px',
                    background: 'rgba(0,0,0,0.25)',
                    borderRadius: 'var(--radius-md)',
                    border: '1px solid var(--border-subtle)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <div>
                    <div style={{ fontWeight: '600', fontSize: '0.88rem' }}>{item.filename}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      Patient: {item.patient_name_detected || 'Auto-detect'} | Confidence:{' '}
                      <strong style={{ color: item.overall_confidence >= 0.9 ? '#34d399' : '#fbbf24' }}>
                        {(item.overall_confidence * 100).toFixed(1)}%
                      </strong>
                    </div>
                  </div>
                  <Link to={`/documents/${item.document_id}`} className="btn btn-primary btn-sm">
                    Inspect
                  </Link>
                </div>
              ))}
            </div>
          ) : (
            <div style={{ textAlign: 'center', padding: '36px 0', color: 'var(--text-muted)' }}>
              <CheckCircle2 size={36} color="#34d399" style={{ margin: '0 auto 10px auto' }} />
              <div>All ingested documents are verified!</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

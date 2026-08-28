import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  FileText,
  CheckCircle2,
  AlertTriangle,
  Users,
  UploadCloud,
  ArrowRight,
  TrendingUp,
  Sparkles,
  Shield,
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

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '28px' }}>
      {/* Top Metrics Row */}
      <div className="grid-4">
        <div className="metric-card">
          <div className="metric-icon-box" style={{ background: 'rgba(14, 165, 233, 0.15)', color: '#38bdf8' }}>
            <FileText size={24} />
          </div>
          <div>
            <div className="metric-value">{docs.length}</div>
            <div className="metric-label">Ingested Documents</div>
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-icon-box" style={{ background: 'rgba(16, 185, 129, 0.15)', color: '#34d399' }}>
            <CheckCircle2 size={24} />
          </div>
          <div>
            <div className="metric-value">{verifiedCount}</div>
            <div className="metric-label">Verified & Stored</div>
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-icon-box" style={{ background: 'rgba(245, 158, 11, 0.15)', color: '#fbbf24' }}>
            <AlertTriangle size={24} />
          </div>
          <div>
            <div className="metric-value">{reviewQueue.total_pending}</div>
            <div className="metric-label">Pending Review</div>
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-icon-box" style={{ background: 'rgba(168, 85, 247, 0.15)', color: '#c084fc' }}>
            <Users size={24} />
          </div>
          <div>
            <div className="metric-value">{patients.length}</div>
            <div className="metric-label">Active Patients</div>
          </div>
        </div>
      </div>

      {/* Synthetic Story Highlight Banner */}
      <div
        className="card"
        style={{
          background: 'linear-gradient(135deg, rgba(14, 165, 233, 0.12), rgba(99, 102, 241, 0.12))',
          border: '1px solid rgba(14, 165, 233, 0.3)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
              <Sparkles size={18} color="#38bdf8" />
              <span style={{ fontSize: '0.8rem', fontWeight: '700', color: '#38bdf8', textTransform: 'uppercase' }}>
                Demonstration Patient Story (P001)
              </span>
            </div>
            <h3 style={{ fontSize: '1.25rem', fontWeight: '800', color: '#fff' }}>
              Eleanor Vance (MRN: P001-EV78)
            </h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.88rem', marginTop: '4px', maxWidth: '700px' }}>
              Comprehensive longitudinal case: Prescriptions (Metformin/Lisinopril), Longitudinal Lab Panels (LOINC 718-7, 1558-6, 6690-2), Hospitalization & Discharge summary, Interactive Timeline, Lab Trends, and HL7 FHIR R4 Bundle.
            </p>
          </div>
          <div style={{ display: 'flex', gap: '10px' }}>
            <Link to="/patients/1" className="btn btn-secondary btn-sm">
              Patient Overview
            </Link>
            <Link to="/timeline/1" className="btn btn-primary btn-sm">
              Longitudinal Timeline <ArrowRight size={14} />
            </Link>
          </div>
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="grid-2">
        {/* Recent Ingested Documents */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <FileText size={18} color="#38bdf8" />
              Recent Documents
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
                      Review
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
            <h3 className="card-title">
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
                      Patient: {item.patient_name_detected || 'Unknown'} | Confidence:{' '}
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

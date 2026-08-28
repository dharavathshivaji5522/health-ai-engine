import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { CheckCircle2, AlertTriangle, FileText, ArrowRight, Filter } from 'lucide-react';
import { getReviewQueue } from '../services/api';

export default function ReviewQueuePage() {
  const [queue, setQueue] = useState({ total_pending: 0, items: [] });
  const [loading, setLoading] = useState(true);
  const [filterType, setFilterType] = useState('ALL');

  useEffect(() => {
    const loadQueue = async () => {
      try {
        const data = await getReviewQueue();
        setQueue(data);
      } catch (err) {
        console.error('Failed to load review queue', err);
      } finally {
        setLoading(false);
      }
    };
    loadQueue();
  }, []);

  const filteredItems = queue.items.filter((item) => {
    if (filterType === 'ALL') return true;
    if (filterType === 'LOW_CONFIDENCE') return item.overall_confidence < 0.85;
    if (filterType === 'WARNINGS') return item.warnings_count > 0;
    return true;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">
              <CheckCircle2 size={22} color="#fbbf24" />
              Clinical Verification Queue ({queue.total_pending} Pending)
            </h3>
            <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Healthcare documents routed for human-in-the-loop review due to confidence thresholds or validation warnings.
            </p>
          </div>

          <div style={{ display: 'flex', gap: '8px' }}>
            <button
              onClick={() => setFilterType('ALL')}
              className={`btn btn-sm ${filterType === 'ALL' ? 'btn-primary' : 'btn-secondary'}`}
            >
              All Items
            </button>
            <button
              onClick={() => setFilterType('LOW_CONFIDENCE')}
              className={`btn btn-sm ${filterType === 'LOW_CONFIDENCE' ? 'btn-primary' : 'btn-secondary'}`}
            >
              Confidence &lt; 85%
            </button>
            <button
              onClick={() => setFilterType('WARNINGS')}
              className={`btn btn-sm ${filterType === 'WARNINGS' ? 'btn-primary' : 'btn-secondary'}`}
            >
              Has Validation Flags
            </button>
          </div>
        </div>

        <table className="data-table">
          <thead>
            <tr>
              <th>Document</th>
              <th>Patient</th>
              <th>Document Type</th>
              <th>Confidence Score</th>
              <th>Notices</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {filteredItems.map((item) => (
              <tr key={item.document_id}>
                <td>
                  <div style={{ fontWeight: '600', color: '#fff' }}>{item.filename}</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    Uploaded: {new Date(item.uploaded_at).toLocaleDateString()}
                  </div>
                </td>
                <td>
                  <div style={{ fontWeight: '600' }}>{item.patient_name_detected || 'Unknown'}</div>
                  {item.patient_id && (
                    <div style={{ fontSize: '0.75rem', color: '#38bdf8' }}>Linked Patient #{item.patient_id}</div>
                  )}
                </td>
                <td>
                  <span style={{ textTransform: 'capitalize' }}>
                    {item.document_type.replace('_', ' ')}
                  </span>
                </td>
                <td>
                  <span
                    style={{
                      padding: '3px 8px',
                      borderRadius: 'var(--radius-full)',
                      fontSize: '0.75rem',
                      fontWeight: '800',
                      background: item.overall_confidence >= 0.9 ? 'rgba(16, 185, 129, 0.15)' : 'rgba(245, 158, 11, 0.15)',
                      color: item.overall_confidence >= 0.9 ? '#34d399' : '#fbbf24',
                    }}
                  >
                    {(item.overall_confidence * 100).toFixed(1)}%
                  </span>
                </td>
                <td>
                  {item.warnings_count > 0 ? (
                    <span style={{ display: 'flex', alignItems: 'center', gap: '4px', color: '#fbbf24', fontSize: '0.8rem' }}>
                      <AlertTriangle size={14} /> {item.warnings_count} Warning(s)
                    </span>
                  ) : (
                    <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>None</span>
                  )}
                </td>
                <td>
                  <Link to={`/documents/${item.document_id}`} className="btn btn-primary btn-sm">
                    Open Reviewer <ArrowRight size={14} />
                  </Link>
                </td>
              </tr>
            ))}
            {filteredItems.length === 0 && (
              <tr>
                <td colSpan={6} style={{ textAlign: 'center', padding: '30px', color: 'var(--text-muted)' }}>
                  No pending documents in review queue matching criteria.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

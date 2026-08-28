import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  Clock,
  Calendar,
  FileText,
  Activity,
  Pill,
  Shield,
  Layers,
  ArrowLeft,
  Loader2,
  ExternalLink,
} from 'lucide-react';
import { getPatientTimeline } from '../services/api';

export default function PatientTimelinePage() {
  const { id } = useParams();
  const [timelineData, setTimelineData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [categoryFilter, setCategoryFilter] = useState('ALL');

  useEffect(() => {
    const loadTimeline = async () => {
      try {
        const data = await getPatientTimeline(id);
        setTimelineData(data);
      } catch (err) {
        console.error('Failed to load timeline', err);
      } finally {
        setLoading(false);
      }
    };
    loadTimeline();
  }, [id]);

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
        <Loader2 size={32} className="animate-spin" color="#0ea5e9" />
      </div>
    );
  }

  if (!timelineData) {
    return <div className="card">Timeline not found for patient.</div>;
  }

  const events = timelineData.timeline.filter((e) => {
    if (categoryFilter === 'ALL') return true;
    return e.event_type.toUpperCase() === categoryFilter;
  });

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
                <Clock size={22} color="#06b6d4" />
                Longitudinal Clinical Timeline & Provenance Trail
              </h3>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                Chronological record for <strong>{timelineData.patient_name}</strong> (MRN: {timelineData.mrn})
              </p>
            </div>
          </div>

          {/* Filter Pills */}
          <div style={{ display: 'flex', gap: '6px' }}>
            {['ALL', 'ENCOUNTER', 'PRESCRIPTION', 'LABORATORY', 'PROCEDURE', 'IMAGING'].map((cat) => (
              <button
                key={cat}
                onClick={() => setCategoryFilter(cat)}
                className={`btn btn-sm ${categoryFilter === cat ? 'btn-primary' : 'btn-secondary'}`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        {/* Timeline Event List */}
        <div className="timeline-list">
          {events.map((ev) => (
            <div key={ev.event_id} className="timeline-item">
              <div className="timeline-node" />
              <div className="timeline-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '8px' }}>
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span style={{ fontWeight: '800', fontSize: '1.05rem', color: '#fff' }}>
                        {ev.title}
                      </span>
                      <span className={`badge badge-${ev.event_type === 'prescription' ? 'verified' : ev.event_type === 'laboratory' ? 'extracted' : 'stored'}`}>
                        {ev.category}
                      </span>
                    </div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                      Facility: {ev.facility} {ev.provider ? `| Attending: ${ev.provider}` : ''}
                    </div>
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <span style={{ fontSize: '0.8rem', color: '#38bdf8', fontWeight: '600' }}>
                      {new Date(ev.timestamp).toLocaleString()}
                    </span>
                    {ev.document_id && (
                      <Link
                        to={`/documents/${ev.document_id}`}
                        className="btn btn-secondary btn-sm"
                        style={{ fontSize: '0.72rem', padding: '3px 8px' }}
                      >
                        <FileText size={12} /> Source Doc <ExternalLink size={10} />
                      </Link>
                    )}
                  </div>
                </div>

                <p style={{ fontSize: '0.88rem', color: 'var(--text-secondary)', lineHeight: '1.5' }}>
                  {ev.description}
                </p>
              </div>
            </div>
          ))}

          {events.length === 0 && (
            <div style={{ textAlign: 'center', padding: '30px', color: 'var(--text-muted)' }}>
              No clinical events found matching selected filter.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

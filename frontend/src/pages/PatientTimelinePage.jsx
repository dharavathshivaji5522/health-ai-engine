import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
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
  User,
  Sparkles,
} from 'lucide-react';
import { getPatientTimeline, getPatients } from '../services/api';

export default function PatientTimelinePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [patients, setPatients] = useState([]);
  const [activePatientId, setActivePatientId] = useState(id || '');
  const [timelineData, setTimelineData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [categoryFilter, setCategoryFilter] = useState('ALL');

  useEffect(() => {
    const fetchPatientsAndData = async () => {
      try {
        const pList = await getPatients();
        setPatients(pList);
        const targetId = id || (pList.length > 0 ? String(pList[0].id) : '');
        setActivePatientId(targetId);

        if (targetId) {
          const data = await getPatientTimeline(targetId);
          setTimelineData(data);
        }
      } catch (err) {
        console.error('Failed to load timeline or patients', err);
      } finally {
        setLoading(false);
      }
    };
    fetchPatientsAndData();
  }, [id]);

  const handlePatientSwitch = async (newId) => {
    setActivePatientId(newId);
    navigate(`/timeline/${newId}`);
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
        <Loader2 size={32} className="animate-spin" color="#0ea5e9" />
      </div>
    );
  }

  if (!timelineData) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
        <Clock size={36} color="#06b6d4" style={{ margin: '0 auto 12px auto' }} />
        <h3>No Timeline Events Found</h3>
        <p style={{ color: 'var(--text-muted)' }}>Select a patient above or upload clinical documents to generate chronological encounters.</p>
      </div>
    );
  }

  const events = timelineData.timeline.filter((e) => {
    if (categoryFilter === 'ALL') return true;
    return e.event_type.toUpperCase() === categoryFilter;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      {/* Patient Switcher Bar */}
      <div className="card" style={{ padding: '14px 20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <User size={18} color="#38bdf8" />
          <span style={{ fontWeight: '700', fontSize: '0.9rem', color: '#fff' }}>Patient Clinical Record:</span>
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
          <Link to={`/lab-trends/${activePatientId}`} className="btn btn-secondary btn-sm">
            Lab Trends
          </Link>
          <Link to={`/fhir-export/${activePatientId}`} className="btn btn-secondary btn-sm">
            FHIR R4
          </Link>
        </div>
      </div>

      {/* Main Timeline Card */}
      <div className="card">
        <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Clock size={22} color="#06b6d4" />
              Longitudinal Clinical Timeline & Provenance Trail
            </h3>
            <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Chronological clinical encounters, orders, labs, and discharges for <strong>{timelineData.patient_name}</strong> (MRN: {timelineData.mrn})
            </p>
          </div>

          {/* Filter Pills */}
          <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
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
                    <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                      <Calendar size={13} style={{ display: 'inline', marginRight: '4px' }} />
                      {new Date(ev.date).toLocaleDateString(undefined, { year: 'numeric', month: 'long', day: 'numeric' })}
                    </div>
                  </div>

                  {ev.document_id && (
                    <Link to={`/documents/${ev.document_id}`} className="btn btn-secondary btn-sm" style={{ fontSize: '0.72rem' }}>
                      <FileText size={12} /> Source Doc
                    </Link>
                  )}
                </div>

                <p style={{ color: 'var(--text-secondary)', fontSize: '0.88rem', margin: '8px 0' }}>
                  {ev.summary}
                </p>

                {/* Structured Details */}
                {ev.details && Object.keys(ev.details).length > 0 && (
                  <div style={{ padding: '10px', background: 'rgba(0,0,0,0.3)', borderRadius: 'var(--radius-md)', marginTop: '8px', fontSize: '0.82rem' }}>
                    {ev.details.medications && (
                      <div><strong>Medications:</strong> {ev.details.medications.join(', ')}</div>
                    )}
                    {ev.details.observations_count !== undefined && (
                      <div><strong>Analytes Measured:</strong> {ev.details.observations_count} laboratory tests</div>
                    )}
                    {ev.details.facility && (
                      <div><strong>Facility:</strong> {ev.details.facility}</div>
                    )}
                    {ev.details.discharge_condition && (
                      <div><strong>Discharge Condition:</strong> {ev.details.discharge_condition}</div>
                    )}
                  </div>
                )}
              </div>
            </div>
          ))}

          {events.length === 0 && (
            <div style={{ textAlign: 'center', padding: '36px', color: 'var(--text-muted)' }}>
              No events found matching category '{categoryFilter}'.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

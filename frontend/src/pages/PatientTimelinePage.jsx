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
  Search,
  ChevronRight,
  Share2,
  LineChart,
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
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    let isMounted = true;
    const fetchPatientsAndData = async () => {
      setLoading(true);
      try {
        const pList = await getPatients();
        if (!isMounted) return;
        setPatients(pList);

        if (id) {
          setActivePatientId(id);
          const data = await getPatientTimeline(id);
          if (!isMounted) return;
          setTimelineData(data);
        } else {
          setActivePatientId('');
          setTimelineData(null);
        }
      } catch (err) {
        console.error('Failed to load timeline or patients', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    fetchPatientsAndData();
    return () => {
      isMounted = false;
    };
  }, [id]);

  const handlePatientSwitch = (newId) => {
    if (newId) {
      navigate(`/timeline/${newId}`);
    } else {
      navigate('/timeline');
    }
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '60vh', gap: '12px' }}>
        <Loader2 size={36} className="animate-spin" color="#0ea5e9" />
        <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Loading clinical timeline events...</span>
      </div>
    );
  }

  // Case 1: No patient selected (/timeline)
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
                <Clock size={28} />
              </div>
              <div>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '800', color: '#fff', margin: 0 }}>
                  Patient Longitudinal Clinical Timeline
                </h2>
                <p style={{ color: 'var(--text-secondary)', margin: '4px 0 0 0', fontSize: '0.88rem' }}>
                  Select a patient to inspect chronological provenance records, encounters, orders, labs, imaging, and hospitalizations.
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
                    <Clock size={18} />
                  </div>
                </div>

                <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <div><strong>DOB:</strong> {p.date_of_birth || 'N/A'} ({p.gender || 'Unknown'})</div>
                  <div><strong>Physician:</strong> {p.primary_physician || 'Unassigned'}</div>
                  <div style={{ display: 'flex', gap: '12px', marginTop: '4px' }}>
                    <span><strong>Documents:</strong> {p.total_documents_count || 0}</span>
                    <span><strong>Encounters:</strong> {p.active_conditions_count || 0}</span>
                  </div>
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
                <span>View Timeline</span>
                <ChevronRight size={14} />
              </button>
            </div>
          ))}
        </div>
      </div>
    );
  }

  const events = (timelineData?.timeline || []).filter((e) => {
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
                {p.full_name} — {p.patient_id} ({p.gender || 'Unknown'})
              </option>
            ))}
          </select>
        </div>

        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <Link to={`/patients/${activePatientId}`} className="btn btn-secondary btn-sm">
            <ArrowLeft size={14} /> View Chart
          </Link>
          <Link to={`/lab-trends/${activePatientId}`} className="btn btn-secondary btn-sm">
            <LineChart size={14} /> Lab Trends
          </Link>
          <Link to={`/insurance/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Shield size={14} /> Insurance
          </Link>
          <Link to={`/fhir-export/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Share2 size={14} /> FHIR R4
          </Link>
        </div>
      </div>

      {/* Timeline Controls & Stats */}
      <div className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
        <div>
          <h3 style={{ margin: 0, fontSize: '1.15rem', color: '#fff' }}>
            Clinical Provenance Trail for {timelineData?.patient_name || 'Patient'}
          </h3>
          <p style={{ margin: '4px 0 0 0', color: 'var(--text-secondary)', fontSize: '0.84rem' }}>
            MRN: {timelineData?.mrn || activePatientId} · {timelineData?.total_events || 0} Total Interconnected Health Events
          </p>
        </div>

        {/* Filters */}
        <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
          {['ALL', 'ENCOUNTER', 'PRESCRIPTION', 'LABORATORY', 'IMAGING', 'PROCEDURE'].map((cat) => (
            <button
              key={cat}
              onClick={() => setCategoryFilter(cat)}
              className={`btn btn-sm ${categoryFilter === cat ? 'btn-primary' : 'btn-secondary'}`}
              style={{ fontSize: '0.78rem', textTransform: 'capitalize' }}
            >
              {cat.toLowerCase()}
            </button>
          ))}
        </div>
      </div>

      {/* Timeline Stream */}
      {events.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
          <Clock size={36} color="#06b6d4" style={{ margin: '0 auto 12px auto' }} />
          <h3 style={{ color: '#fff' }}>No Events in Selected Category</h3>
          <p style={{ color: 'var(--text-muted)' }}>Try selecting 'ALL' or ingest clinical documents for this patient.</p>
        </div>
      ) : (
        <div style={{ position: 'relative', paddingLeft: '28px', borderLeft: '2px dashed rgba(56, 189, 248, 0.3)', marginLeft: '14px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {events.map((evt) => (
            <div key={evt.event_id} className="card" style={{ position: 'relative', padding: '18px 20px' }}>
              {/* Timeline Pin */}
              <div
                style={{
                  position: 'absolute',
                  left: '-37px',
                  top: '20px',
                  width: '16px',
                  height: '16px',
                  borderRadius: '50%',
                  background: '#0284c7',
                  border: '3px solid #0f172a',
                  boxShadow: '0 0 8px #0284c7',
                }}
              />

              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '10px' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span className="badge badge-verified" style={{ textTransform: 'uppercase', fontSize: '0.72rem' }}>
                      {evt.event_type}
                    </span>
                    <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <Calendar size={13} /> {new Date(evt.timestamp).toLocaleDateString()} {new Date(evt.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </span>
                  </div>
                  <h4 style={{ fontSize: '1.05rem', fontWeight: '700', color: '#fff', margin: '8px 0 4px 0' }}>
                    {evt.title}
                  </h4>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.88rem', margin: 0 }}>
                    {evt.description}
                  </p>
                </div>

                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textAlign: 'right' }}>
                  {evt.facility && <div>{evt.facility}</div>}
                  {evt.provider && <div style={{ color: '#38bdf8' }}>{evt.provider}</div>}
                  {evt.document_id && (
                    <Link to="/documents" style={{ color: '#38bdf8', textDecoration: 'none', display: 'inline-flex', alignItems: 'center', gap: '3px', marginTop: '4px' }}>
                      <FileText size={12} /> Source Doc
                    </Link>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

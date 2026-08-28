import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  LineChart as LineChartIcon,
  Activity,
  ArrowLeft,
  Loader2,
  TrendingDown,
  TrendingUp,
  Minus,
  CheckCircle2,
  AlertTriangle,
  User,
  Clock,
  Share2,
  FileText,
  Search,
  ChevronRight,
  Shield,
} from 'lucide-react';
import { getPatientLabTrends, getPatients } from '../services/api';

export default function LabTrendsPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [patients, setPatients] = useState([]);
  const [activePatientId, setActivePatientId] = useState(id || '');
  const [trendsData, setTrendsData] = useState(null);
  const [selectedAnalyte, setSelectedAnalyte] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    let isMounted = true;

    const loadData = async () => {
      setLoading(true);
      setError(null);
      try {
        const pList = await getPatients();
        if (!isMounted) return;
        setPatients(pList);

        if (id) {
          setActivePatientId(id);
          try {
            const data = await getPatientLabTrends(id);
            if (!isMounted) return;
            setTrendsData(data);
            if (data && data.analytes && data.analytes.length > 0) {
              setSelectedAnalyte(data.analytes[0]);
            } else {
              setSelectedAnalyte(null);
            }
          } catch (fetchErr) {
            console.error('Error fetching lab trends for patient', id, fetchErr);
            if (isMounted) {
              setError(`Unable to retrieve lab trends for patient identifier "${id}".`);
              setTrendsData(null);
            }
          }
        } else {
          setActivePatientId('');
          setTrendsData(null);
          setSelectedAnalyte(null);
        }
      } catch (err) {
        console.error('Failed to load patient list', err);
        if (isMounted) {
          setError('Failed to connect to patient database service.');
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    };

    loadData();

    return () => {
      isMounted = false;
    };
  }, [id]);

  const handlePatientSwitch = (newId) => {
    if (newId) {
      navigate(`/lab-trends/${newId}`);
    } else {
      navigate('/lab-trends');
    }
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '60vh', gap: '12px' }}>
        <Loader2 size={36} className="animate-spin" color="#0ea5e9" />
        <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Loading laboratory analytics & trends...</span>
      </div>
    );
  }

  // Case 1: No Patient ID supplied in route (/lab-trends) -> Show Patient Selection Workspace
  if (!id) {
    const filteredPatients = patients.filter((p) => {
      const q = searchQuery.toLowerCase();
      return (
        p.full_name?.toLowerCase().includes(q) ||
        p.patient_id?.toLowerCase().includes(q) ||
        p.blood_group?.toLowerCase().includes(q)
      );
    });

    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
        {/* Header Banner */}
        <div className="card" style={{ padding: '24px', background: 'linear-gradient(135deg, rgba(14, 165, 233, 0.12) 0%, rgba(30, 41, 59, 0.6) 100%)', border: '1px solid rgba(14, 165, 233, 0.25)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
              <div style={{ padding: '12px', background: 'rgba(14, 165, 233, 0.2)', borderRadius: '10px', color: '#38bdf8' }}>
                <LineChartIcon size={28} />
              </div>
              <div>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '800', color: '#fff', margin: 0 }}>
                  Laboratory Trends & Longitudinal Analytics
                </h2>
                <p style={{ color: 'var(--text-secondary)', margin: '4px 0 0 0', fontSize: '0.88rem' }}>
                  Select a patient from the clinical cohort below to inspect LOINC-standardized longitudinal analytes, statistical means, observed ranges, and trajectories.
                </p>
              </div>
            </div>

            {/* Quick Search */}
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

        {/* Patient Selection Cohort Grid */}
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
                transition: 'transform 0.15s ease, border-color 0.15s ease',
                cursor: 'pointer',
              }}
              onClick={() => handlePatientSwitch(p.id)}
            >
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '8px' }}>
                  <div>
                    <h3 style={{ fontSize: '1.1rem', fontWeight: '700', color: '#fff', margin: 0 }}>
                      {p.full_name}
                    </h3>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '4px' }}>
                      <span className="badge badge-verified" style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem' }}>
                        {p.patient_id}
                      </span>
                      {p.blood_group && (
                        <span className="badge" style={{ background: 'rgba(239, 68, 68, 0.15)', color: '#f87171', border: '1px solid rgba(239, 68, 68, 0.3)' }}>
                          {p.blood_group}
                        </span>
                      )}
                    </div>
                  </div>
                  <div style={{ padding: '8px', background: 'rgba(56, 189, 248, 0.1)', borderRadius: '8px', color: '#38bdf8' }}>
                    <Activity size={18} />
                  </div>
                </div>

                <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '4px', marginTop: '12px' }}>
                  <div><strong>DOB:</strong> {p.date_of_birth || 'N/A'} ({p.gender || 'Unknown'})</div>
                  <div><strong>Physician:</strong> {p.primary_physician || 'Unassigned'}</div>
                  <div style={{ display: 'flex', gap: '12px', marginTop: '4px' }}>
                    <span><strong>Documents:</strong> {p.total_documents_count || 0}</span>
                    <span><strong>Conditions:</strong> {p.active_conditions_count || 0}</span>
                    <span><strong>Medications:</strong> {p.active_medications_count || 0}</span>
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
                <span>Inspect Lab Trends</span>
                <ChevronRight size={14} />
              </button>
            </div>
          ))}
        </div>

        {filteredPatients.length === 0 && (
          <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
            <User size={36} color="#64748b" style={{ margin: '0 auto 12px auto' }} />
            <h3>No Patients Matching Query</h3>
            <p style={{ color: 'var(--text-muted)' }}>Try adjusting your search criteria or register a new patient.</p>
            <Link to="/patients/new" className="btn btn-primary btn-sm" style={{ marginTop: '12px', display: 'inline-flex' }}>
              + Add New Patient
            </Link>
          </div>
        )}
      </div>
    );
  }

  // Case 2: Error State
  if (error) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <div className="card" style={{ textAlign: 'center', padding: '40px', borderColor: 'rgba(239, 68, 68, 0.4)' }}>
          <AlertTriangle size={40} color="#ef4444" style={{ margin: '0 auto 12px auto' }} />
          <h3 style={{ color: '#ef4444' }}>Lab Analytics Notice</h3>
          <p style={{ color: 'var(--text-secondary)', maxWidth: '500px', margin: '8px auto 20px auto' }}>{error}</p>
          <div style={{ display: 'flex', justifyContent: 'center', gap: '12px' }}>
            <button onClick={() => navigate('/lab-trends')} className="btn btn-secondary btn-sm">
              <ArrowLeft size={14} /> Select Another Patient
            </button>
            <Link to="/patients" className="btn btn-primary btn-sm">
              <User size={14} /> Patient Registry
            </Link>
          </div>
        </div>
      </div>
    );
  }

  // Case 3: Patient Selected (/lab-trends/:id)
  const currentPatient = patients.find((p) => String(p.id) === String(activePatientId) || p.patient_id === activePatientId) || {
    full_name: trendsData?.patient_name || `Patient #${activePatientId}`,
    patient_id: trendsData?.mrn || activePatientId,
  };

  // Safe data points construction
  const safeDataPoints = selectedAnalyte
    ? selectedAnalyte.data_points ||
      (selectedAnalyte.dates || []).map((date, idx) => ({
        date,
        value: selectedAnalyte.values ? selectedAnalyte.values[idx] : 'N/A',
        abnormal: selectedAnalyte.abnormal_flags ? selectedAnalyte.abnormal_flags[idx] !== 'Normal' : false,
        flag: selectedAnalyte.abnormal_flags ? selectedAnalyte.abnormal_flags[idx] : 'Normal',
      }))
    : [];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      {/* Top Patient Switcher Bar */}
      <div className="card" style={{ padding: '14px 20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <User size={18} color="#38bdf8" />
          <span style={{ fontWeight: '700', fontSize: '0.9rem', color: '#fff' }}>Patient Lab Record:</span>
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
          <Link to={`/insurance/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Shield size={14} /> Insurance
          </Link>
          <Link to={`/fhir-export/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Share2 size={14} /> FHIR R4
          </Link>
        </div>
      </div>

      {/* Lab Trends Content */}
      {(!trendsData || !trendsData.analytes || trendsData.analytes.length === 0) ? (
        <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
          <Activity size={36} color="#06b6d4" style={{ margin: '0 auto 12px auto' }} />
          <h3 style={{ color: '#fff' }}>No Longitudinal Lab Results</h3>
          <p style={{ color: 'var(--text-muted)', maxWidth: '500px', margin: '8px auto 16px auto' }}>
            No quantitative laboratory observations are currently recorded for <strong>{currentPatient.full_name}</strong> ({currentPatient.patient_id}).
          </p>
          <Link to={`/upload?patientId=${activePatientId}`} className="btn btn-primary btn-sm">
            <FileText size={14} /> Ingest Laboratory Report
          </Link>
        </div>
      ) : (
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <LineChartIcon size={22} color="#0ea5e9" />
                Longitudinal Laboratory Trend Analytics & Statistical Variations
              </h3>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                Standardized LOINC normalization for <strong>{trendsData.patient_name || currentPatient.full_name}</strong> (MRN: {trendsData.mrn || currentPatient.patient_id})
              </p>
            </div>
          </div>

          {/* Analyte Selection Pills */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '24px' }}>
            {trendsData.analytes.map((a) => (
              <button
                key={a.test_name}
                onClick={() => setSelectedAnalyte(a)}
                className={`btn btn-sm ${selectedAnalyte?.test_name === a.test_name ? 'btn-primary' : 'btn-secondary'}`}
              >
                {a.test_name} ({a.latest_value} {a.units})
              </button>
            ))}
          </div>

          {/* Selected Analyte Deep Dive */}
          {selectedAnalyte && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              {/* Stat Cards */}
              <div className="grid-4">
                <div className="metric-card">
                  <div>
                    <div className="metric-value" style={{ color: '#38bdf8' }}>
                      {selectedAnalyte.latest_value} <span style={{ fontSize: '1rem' }}>{selectedAnalyte.units}</span>
                    </div>
                    <div className="metric-label">Latest Recorded Value</div>
                  </div>
                </div>

                <div className="metric-card">
                  <div>
                    <div className="metric-value" style={{ color: '#34d399' }}>
                      {selectedAnalyte.mean_value != null ? selectedAnalyte.mean_value.toFixed(1) : '—'} <span style={{ fontSize: '1rem' }}>{selectedAnalyte.units}</span>
                    </div>
                    <div className="metric-label">Observed Longitudinal Mean</div>
                  </div>
                </div>

                <div className="metric-card">
                  <div>
                    <div className="metric-value" style={{ color: '#c084fc' }}>
                      {selectedAnalyte.min_value} - {selectedAnalyte.max_value}
                    </div>
                    <div className="metric-label">Observed Value Range</div>
                  </div>
                </div>

                <div className="metric-card">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    {(selectedAnalyte.trajectory === 'improving' || selectedAnalyte.trend_direction === 'decreasing') ? (
                      <TrendingDown size={28} color="#34d399" />
                    ) : (selectedAnalyte.trajectory === 'worsening' || selectedAnalyte.trend_direction === 'increasing') ? (
                      <TrendingUp size={28} color="#fb7185" />
                    ) : (
                      <Minus size={28} color="#38bdf8" />
                    )}
                    <div>
                      <div className="metric-value" style={{ textTransform: 'capitalize', fontSize: '1.2rem' }}>
                        {selectedAnalyte.trajectory || selectedAnalyte.trend_direction || 'Stable'}
                      </div>
                      <div className="metric-label">Clinical Trajectory</div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Data Table with Normalized LOINC codes */}
              <div>
                <h4 style={{ fontSize: '0.95rem', fontWeight: '700', marginBottom: '10px', color: '#fff' }}>
                  Measurement History & LOINC Mapping ({selectedAnalyte.loinc_code || 'LOINC Standardized'})
                </h4>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Measurement Date</th>
                      <th>Observed Value</th>
                      <th>Normalized LOINC</th>
                      <th>Reference Interval</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {safeDataPoints.map((pt, idx) => (
                      <tr key={idx}>
                        <td>{pt.date ? new Date(pt.date).toLocaleDateString() : 'N/A'}</td>
                        <td>
                          <strong style={{ color: '#fff' }}>{pt.value}</strong> {selectedAnalyte.units}
                        </td>
                        <td>
                          <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem', color: '#38bdf8' }}>
                            {selectedAnalyte.loinc_code || 'LOINC Standardized'}
                          </span>
                        </td>
                        <td style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                          {selectedAnalyte.reference_range || 'Normal Clinical Range'}
                        </td>
                        <td>
                          <span className={`badge badge-${pt.abnormal ? 'review' : 'verified'}`}>
                            {pt.abnormal ? (pt.flag || 'Abnormal') : 'Within Normal Limit'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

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
  User,
  Clock,
  Share2,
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

  useEffect(() => {
    const loadPatientsAndTrends = async () => {
      try {
        const pList = await getPatients();
        setPatients(pList);
        const targetId = id || (pList.length > 0 ? String(pList[0].id) : '');
        setActivePatientId(targetId);

        if (targetId) {
          const data = await getPatientLabTrends(targetId);
          setTrendsData(data);
          if (data.analytes && data.analytes.length > 0) {
            setSelectedAnalyte(data.analytes[0]);
          } else {
            setSelectedAnalyte(null);
          }
        }
      } catch (err) {
        console.error('Failed to load lab trends or patients', err);
      } finally {
        setLoading(false);
      }
    };
    loadPatientsAndTrends();
  }, [id]);

  const handlePatientSwitch = (newId) => {
    setActivePatientId(newId);
    navigate(`/lab-trends/${newId}`);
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
          <span style={{ fontWeight: '700', fontSize: '0.9rem', color: '#fff' }}>Patient Lab Record:</span>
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

      {/* Lab Trends Content */}
      {(!trendsData || !trendsData.analytes || trendsData.analytes.length === 0) ? (
        <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
          <Activity size={36} color="#06b6d4" style={{ margin: '0 auto 12px auto' }} />
          <h3>No Longitudinal Lab Results</h3>
          <p style={{ color: 'var(--text-muted)' }}>No quantitative laboratory observations are recorded for this patient yet.</p>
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
                Standardized LOINC normalization for <strong>{trendsData.patient_name}</strong> (MRN: {trendsData.mrn})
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
                      {selectedAnalyte.mean_value ? selectedAnalyte.mean_value.toFixed(1) : '—'} <span style={{ fontSize: '1rem' }}>{selectedAnalyte.units}</span>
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
                    {selectedAnalyte.trajectory === 'improving' ? (
                      <TrendingDown size={28} color="#34d399" />
                    ) : selectedAnalyte.trajectory === 'worsening' ? (
                      <TrendingUp size={28} color="#fb7185" />
                    ) : (
                      <Minus size={28} color="#38bdf8" />
                    )}
                    <div>
                      <div className="metric-value" style={{ textTransform: 'capitalize', fontSize: '1.2rem' }}>
                        {selectedAnalyte.trajectory || 'Stable'}
                      </div>
                      <div className="metric-label">Clinical Trajectory</div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Data Table with Normalized LOINC codes */}
              <div>
                <h4 style={{ fontSize: '0.95rem', fontWeight: '700', marginBottom: '10px', color: '#fff' }}>
                  Measurement History & LOINC Mapping ({selectedAnalyte.loinc_code || 'Unmapped'})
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
                    {selectedAnalyte.data_points.map((pt, idx) => (
                      <tr key={idx}>
                        <td>{new Date(pt.date).toLocaleDateString()}</td>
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
                            {pt.abnormal ? 'Abnormal' : 'Within Normal Limit'}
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

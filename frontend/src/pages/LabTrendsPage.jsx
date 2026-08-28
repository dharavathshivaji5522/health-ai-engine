import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  LineChart as LineChartIcon,
  Activity,
  ArrowLeft,
  Loader2,
  TrendingDown,
  TrendingUp,
  Minus,
  CheckCircle2,
} from 'lucide-react';
import { getPatientLabTrends } from '../services/api';

export default function LabTrendsPage() {
  const { id } = useParams();
  const [trendsData, setTrendsData] = useState(null);
  const [selectedAnalyte, setSelectedAnalyte] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadTrends = async () => {
      try {
        const data = await getPatientLabTrends(id);
        setTrendsData(data);
        if (data.analytes && data.analytes.length > 0) {
          setSelectedAnalyte(data.analytes[0]);
        }
      } catch (err) {
        console.error('Failed to load lab trends', err);
      } finally {
        setLoading(false);
      }
    };
    loadTrends();
  }, [id]);

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
        <Loader2 size={32} className="animate-spin" color="#0ea5e9" />
      </div>
    );
  }

  if (!trendsData || !trendsData.analytes || trendsData.analytes.length === 0) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
        <Activity size={36} color="#06b6d4" style={{ margin: '0 auto 12px auto' }} />
        <h3>No Longitudinal Observations Available</h3>
        <p style={{ color: 'var(--text-muted)' }}>No quantitative laboratory results recorded for this patient yet.</p>
      </div>
    );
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
                <LineChartIcon size={22} color="#0ea5e9" />
                Longitudinal Laboratory Trend Analytics & Statistical Variations
              </h3>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                Grounded calculations (Pandas/NumPy) for <strong>{trendsData.patient_name}</strong> (MRN: {trendsData.mrn})
              </p>
            </div>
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
                  <div className="metric-value">
                    {selectedAnalyte.mean_value} <span style={{ fontSize: '1rem' }}>{selectedAnalyte.units}</span>
                  </div>
                  <div className="metric-label">Mean (Average)</div>
                </div>
              </div>

              <div className="metric-card">
                <div>
                  <div className="metric-value">
                    {selectedAnalyte.min_value} - {selectedAnalyte.max_value}
                  </div>
                  <div className="metric-label">Observed Range</div>
                </div>
              </div>

              <div className="metric-card">
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    {selectedAnalyte.trend_direction === 'decreasing' ? (
                      <TrendingDown size={28} color="#34d399" />
                    ) : selectedAnalyte.trend_direction === 'increasing' ? (
                      <TrendingUp size={28} color="#fbbf24" />
                    ) : (
                      <Minus size={28} color="#38bdf8" />
                    )}
                    <span style={{ fontSize: '1.25rem', fontWeight: '800', textTransform: 'capitalize' }}>
                      {selectedAnalyte.trend_direction}
                    </span>
                  </div>
                  <div className="metric-label">Trajectory</div>
                </div>
              </div>
            </div>

            {/* Time Series Data Visualization Table */}
            <div style={{ background: 'rgba(0,0,0,0.25)', padding: '20px', borderRadius: 'var(--radius-lg)', border: '1px solid var(--border-subtle)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '16px' }}>
                <h4 style={{ fontSize: '1rem', fontWeight: '700', color: '#fff' }}>
                  {selectedAnalyte.test_name} — Longitudinal Time Series ({selectedAnalyte.data_points_count} Readings)
                </h4>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#38bdf8' }}>
                  LOINC: {selectedAnalyte.loinc_code || 'Unmapped'} | Standard Reference: {selectedAnalyte.reference_range}
                </span>
              </div>

              <table className="data-table">
                <thead>
                  <tr>
                    <th>Observation Date</th>
                    <th>Result Value</th>
                    <th>Reference Interval</th>
                    <th>Clinical Flag</th>
                    <th>Visual Deviation</th>
                  </tr>
                </thead>
                <tbody>
                  {selectedAnalyte.dates.map((dt, idx) => {
                    const val = selectedAnalyte.values[idx];
                    const flag = selectedAnalyte.abnormal_flags[idx];
                    const isHigh = flag.toLowerCase() === 'high';
                    return (
                      <tr key={idx}>
                        <td style={{ color: '#fff', fontWeight: '600' }}>{dt}</td>
                        <td>
                          <strong>{val}</strong> {selectedAnalyte.units}
                        </td>
                        <td style={{ color: 'var(--text-muted)' }}>{selectedAnalyte.reference_range}</td>
                        <td>
                          <span
                            style={{
                              padding: '2px 8px',
                              borderRadius: '4px',
                              fontSize: '0.75rem',
                              fontWeight: '800',
                              background: isHigh ? 'rgba(244, 63, 94, 0.2)' : 'rgba(16, 185, 129, 0.2)',
                              color: isHigh ? '#fb7185' : '#34d399',
                            }}
                          >
                            {flag}
                          </span>
                        </td>
                        <td style={{ width: '220px' }}>
                          <div
                            style={{
                              height: '8px',
                              width: '100%',
                              background: 'rgba(255,255,255,0.08)',
                              borderRadius: '4px',
                              overflow: 'hidden',
                            }}
                          >
                            <div
                              style={{
                                height: '100%',
                                width: `${Math.min(100, Math.max(10, (val / selectedAnalyte.max_value) * 100))}%`,
                                background: isHigh
                                  ? 'linear-gradient(90deg, #f59e0b, #f43f5e)'
                                  : 'linear-gradient(90deg, #06b6d4, #10b981)',
                              }}
                            />
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

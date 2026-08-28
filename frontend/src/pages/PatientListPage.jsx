import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Users, Search, Activity, ArrowRight, Sparkles, Droplet, ShieldAlert } from 'lucide-react';
import { getPatients } from '../services/api';

export default function PatientListPage() {
  const [patients, setPatients] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadPatients = async () => {
      try {
        const data = await getPatients();
        setPatients(data);
      } catch (err) {
        console.error('Failed to load patients', err);
      } finally {
        setLoading(false);
      }
    };
    loadPatients();
  }, []);

  const filtered = patients.filter((p) => {
    return (
      p.full_name.toLowerCase().includes(search.toLowerCase()) ||
      p.patient_id.toLowerCase().includes(search.toLowerCase())
    );
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">
              <Users size={22} color="#a855f7" />
              Patient Records Registry
            </h3>
            <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Structured longitudinal patient records linked deterministically across all healthcare documents and clinical encounters.
            </p>
          </div>
        </div>

        <div style={{ marginBottom: '20px' }}>
          <input
            type="text"
            placeholder="Search by Patient Name or MRN (e.g., Eleanor Vance, P001)..."
            className="form-input"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <table className="data-table">
          <thead>
            <tr>
              <th>Patient MRN</th>
              <th>Full Name & Demographics</th>
              <th>Blood Group</th>
              <th>Active Conditions</th>
              <th>Medications</th>
              <th>Safety Alerts</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((p) => (
              <tr key={p.id}>
                <td>
                  <span style={{ fontFamily: 'var(--font-mono)', fontWeight: '700', color: '#38bdf8' }}>
                    {p.patient_id}
                  </span>
                </td>
                <td>
                  <div style={{ fontWeight: '700', color: '#fff', display: 'flex', alignItems: 'center', gap: '6px' }}>
                    {p.full_name}
                    {p.patient_id.includes('P001') && <Sparkles size={14} color="#38bdf8" />}
                  </div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                    DOB: {p.date_of_birth} ({p.gender}) {p.preferred_language && `• ${p.preferred_language}`}
                  </div>
                </td>
                <td>
                  {p.blood_group ? (
                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: '3px', fontWeight: '700', color: '#f87171' }}>
                      <Droplet size={12} /> {p.blood_group}
                    </span>
                  ) : (
                    <span style={{ color: 'var(--text-muted)' }}>—</span>
                  )}
                </td>
                <td>
                  <span className="badge badge-verified">{p.active_conditions_count} Active</span>
                </td>
                <td>
                  <span className="badge badge-extracted">{p.active_medications_count} Rx</span>
                </td>
                <td>
                  {p.critical_alerts && p.critical_alerts.length > 0 ? (
                    <span
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '4px',
                        padding: '2px 6px',
                        borderRadius: '4px',
                        background: 'rgba(239, 68, 68, 0.2)',
                        color: '#f87171',
                        fontSize: '0.72rem',
                        fontWeight: '700',
                      }}
                    >
                      <ShieldAlert size={12} /> {p.critical_alerts.length} Alert{p.critical_alerts.length > 1 ? 's' : ''}
                    </span>
                  ) : (
                    <span className="badge badge-stored">None</span>
                  )}
                </td>
                <td>
                  <Link to={`/patients/${p.id}`} className="btn btn-primary btn-sm">
                    View Chart <ArrowRight size={14} />
                  </Link>
                </td>
              </tr>
            ))}
            {filtered.length === 0 && (
              <tr>
                <td colSpan={7} style={{ textAlign: 'center', padding: '30px', color: 'var(--text-muted)' }}>
                  No patients found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

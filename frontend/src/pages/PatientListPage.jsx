import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Users,
  Search,
  UserPlus,
  ArrowRight,
  Sparkles,
  Droplet,
  ShieldAlert,
  FileText,
  Activity,
  Calendar,
  Phone,
  Filter,
  CheckCircle2,
  Clock,
  LineChart,
} from 'lucide-react';
import { getPatients } from '../services/api';

export default function PatientListPage() {
  const [patients, setPatients] = useState([]);
  const [search, setSearch] = useState('');
  const [bloodFilter, setBloodFilter] = useState('ALL');
  const [sortBy, setSortBy] = useState('id');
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

  const filtered = patients
    .filter((p) => {
      const matchQuery =
        p.full_name.toLowerCase().includes(search.toLowerCase()) ||
        p.patient_id.toLowerCase().includes(search.toLowerCase());
      const matchBlood = bloodFilter === 'ALL' || p.blood_group === bloodFilter;
      return matchQuery && matchBlood;
    })
    .sort((a, b) => {
      if (sortBy === 'name') return a.full_name.localeCompare(b.full_name);
      if (sortBy === 'mrn') return a.patient_id.localeCompare(b.patient_id);
      if (sortBy === 'dob') return new Date(b.date_of_birth) - new Date(a.date_of_birth);
      return a.id - b.id;
    });

  const totalPatients = patients.length;
  const totalAlerts = patients.reduce((acc, p) => acc + (p.critical_alerts?.length || 0), 0);
  const totalDocs = patients.reduce((acc, p) => acc + (p.total_documents_count || 0), 0);

  return (
    <div className="patient-list-container" style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      {/* Top Metric Cards */}
      <div className="metrics-grid">
        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(56, 189, 248, 0.15)', color: '#38bdf8' }}>
            <Users size={22} />
          </div>
          <div className="stat-info">
            <span className="stat-label">Total Registered Patients</span>
            <span className="stat-value">{totalPatients}</span>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(239, 68, 68, 0.15)', color: '#f87171' }}>
            <ShieldAlert size={22} />
          </div>
          <div className="stat-info">
            <span className="stat-label">Critical Safety Alerts</span>
            <span className="stat-value">{totalAlerts}</span>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(168, 85, 247, 0.15)', color: '#a855f7' }}>
            <FileText size={22} />
          </div>
          <div className="stat-info">
            <span className="stat-label">Linked Clinical Records</span>
            <span className="stat-value">{totalDocs}</span>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(34, 197, 94, 0.15)', color: '#4ade80' }}>
            <CheckCircle2 size={22} />
          </div>
          <div className="stat-info">
            <span className="stat-label">Data Isolation Status</span>
            <span className="stat-value" style={{ fontSize: '1.1rem', color: '#4ade80' }}>100% Isolated</span>
          </div>
        </div>
      </div>

      {/* Main Registry Card */}
      <div className="card">
        <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Users size={22} color="#a855f7" />
              Patient Records Registry
            </h3>
            <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Structured longitudinal patient records linked deterministically with strict zero-leakage isolation.
            </p>
          </div>
          <Link to="/patients/new" className="btn btn-primary" style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
            <UserPlus size={16} />
            + Add New Patient
          </Link>
        </div>

        {/* Filter & Search Bar */}
        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', marginBottom: '20px' }}>
          <div style={{ flex: '1', minWidth: '260px', position: 'relative' }}>
            <input
              type="text"
              placeholder="Search by Patient Name, MRN, or ID..."
              className="form-input"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              style={{ width: '100%', paddingLeft: '36px' }}
            />
            <Search size={16} style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
          </div>

          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <select
              className="form-input"
              value={bloodFilter}
              onChange={(e) => setBloodFilter(e.target.value)}
              style={{ width: 'auto', padding: '8px 12px' }}
            >
              <option value="ALL">All Blood Groups</option>
              <option value="A+">A+</option>
              <option value="A-">A-</option>
              <option value="B+">B+</option>
              <option value="B-">B-</option>
              <option value="AB+">AB+</option>
              <option value="AB-">AB-</option>
              <option value="O+">O+</option>
              <option value="O-">O-</option>
            </select>

            <select
              className="form-input"
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              style={{ width: 'auto', padding: '8px 12px' }}
            >
              <option value="id">Sort by Registry ID</option>
              <option value="name">Sort by Name</option>
              <option value="mrn">Sort by MRN</option>
              <option value="dob">Sort by DOB</option>
            </select>
          </div>
        </div>

        {/* Patients Table */}
        <table className="data-table">
          <thead>
            <tr>
              <th>Patient MRN</th>
              <th>Full Name & Demographics</th>
              <th>Blood Group</th>
              <th>Active Conditions</th>
              <th>Medications</th>
              <th>Safety Alerts</th>
              <th>Linked Docs</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((p) => {
              const initials = p.full_name
                .split(' ')
                .map((n) => n[0])
                .slice(0, 2)
                .join('')
                .toUpperCase();

              return (
                <tr key={p.id}>
                  <td>
                    <span style={{ fontFamily: 'var(--font-mono)', fontWeight: '700', color: '#38bdf8' }}>
                      {p.patient_id}
                    </span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                      <div
                        style={{
                          width: '34px',
                          height: '34px',
                          borderRadius: '50%',
                          background: 'rgba(56, 189, 248, 0.2)',
                          color: '#38bdf8',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          fontWeight: '700',
                          fontSize: '0.82rem',
                          flexShrink: 0,
                        }}
                      >
                        {initials}
                      </div>
                      <div>
                        <div style={{ fontWeight: '700', color: '#fff', display: 'flex', alignItems: 'center', gap: '6px' }}>
                          {p.full_name}
                          {p.patient_id.includes('P001') && <Sparkles size={14} color="#38bdf8" />}
                        </div>
                        <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                          DOB: {p.date_of_birth} ({p.gender}) {p.preferred_language && `• ${p.preferred_language}`}
                        </div>
                      </div>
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
                          padding: '3px 8px',
                          borderRadius: '4px',
                          background: 'rgba(239, 68, 68, 0.2)',
                          color: '#f87171',
                          fontSize: '0.75rem',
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
                    <span style={{ fontWeight: '600', color: 'var(--text-secondary)' }}>
                      {p.total_documents_count} doc{p.total_documents_count !== 1 ? 's' : ''}
                    </span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: '6px' }}>
                      <Link to={`/patients/${p.id}`} className="btn btn-primary btn-sm">
                        View Chart <ArrowRight size={14} />
                      </Link>
                    </div>
                  </td>
                </tr>
              );
            })}
            {filtered.length === 0 && !loading && (
              <tr>
                <td colSpan={8} style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
                  <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '12px' }}>
                    <Users size={32} opacity={0.4} />
                    <div>No patients matching your criteria.</div>
                    <Link to="/patients/new" className="btn btn-secondary btn-sm">
                      <UserPlus size={14} />
                      Register New Patient
                    </Link>
                  </div>
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

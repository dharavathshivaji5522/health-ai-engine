import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  Users,
  Activity,
  FileText,
  Clock,
  LineChart,
  Shield,
  Share2,
  Calendar,
  Phone,
  Mail,
  MapPin,
  Loader2,
  Pill,
  Sparkles,
} from 'lucide-react';
import { getPatient, getPatientMedications, getPatientObservations, getPatientReports } from '../services/api';

export default function PatientDashboardPage() {
  const { id } = useParams();
  const [patient, setPatient] = useState(null);
  const [meds, setMeds] = useState([]);
  const [obs, setObs] = useState([]);
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadData = async () => {
      try {
        const [pData, mData, oData, rData] = await Promise.all([
          getPatient(id),
          getPatientMedications(id),
          getPatientObservations(id),
          getPatientReports(id),
        ]);
        setPatient(pData);
        setMeds(mData);
        setObs(oData);
        setReports(rData);
      } catch (err) {
        console.error('Failed to load patient profile', err);
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, [id]);

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
        <Loader2 size={32} className="animate-spin" color="#0ea5e9" />
      </div>
    );
  }

  if (!patient) {
    return <div className="card">Patient record not found.</div>;
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      {/* Patient Demographic Banner */}
      <div
        className="card"
        style={{
          background: 'linear-gradient(135deg, rgba(15, 23, 42, 0.9), rgba(30, 41, 59, 0.8))',
          border: '1px solid rgba(14, 165, 233, 0.3)',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '20px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
              <h2 style={{ fontSize: '1.6rem', fontWeight: '800', color: '#fff' }}>
                {patient.first_name} {patient.last_name}
              </h2>
              <span className="badge badge-stored">MRN: {patient.patient_id}</span>
              {patient.patient_id.includes('P001') && (
                <span className="badge badge-verified" style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <Sparkles size={12} /> Primary Demo Story
                </span>
              )}
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '20px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
              <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                <Calendar size={15} color="#38bdf8" /> DOB: {patient.date_of_birth} ({patient.gender})
              </span>
              {patient.contact_phone && (
                <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Phone size={15} color="#34d399" /> {patient.contact_phone}
                </span>
              )}
              {patient.contact_email && (
                <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Mail size={15} color="#c084fc" /> {patient.contact_email}
                </span>
              )}
              {patient.address && (
                <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <MapPin size={15} color="#fbbf24" /> {patient.address}
                </span>
              )}
            </div>
          </div>

          {/* Quick Action Navigation */}
          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <Link to={`/timeline/${patient.id}`} className="btn btn-primary btn-sm">
              <Clock size={15} /> Timeline
            </Link>
            <Link to={`/lab-trends/${patient.id}`} className="btn btn-secondary btn-sm">
              <LineChart size={15} /> Lab Trends
            </Link>
            <Link to={`/insurance/${patient.id}`} className="btn btn-secondary btn-sm">
              <Shield size={15} /> Insurance
            </Link>
            <Link to={`/fhir-export/${patient.id}`} className="btn btn-secondary btn-sm">
              <Share2 size={15} /> FHIR R4
            </Link>
          </div>
        </div>
      </div>

      {/* Grid: Medications & Lab Observations */}
      <div className="grid-2">
        {/* Active Medications */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Pill size={18} color="#34d399" />
              Active Prescriptions & Medications ({meds.length})
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {meds.map((m) => (
              <div
                key={m.id}
                style={{
                  padding: '12px 16px',
                  background: 'rgba(0,0,0,0.25)',
                  borderRadius: 'var(--radius-md)',
                  border: '1px solid var(--border-subtle)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                  <span style={{ fontWeight: '700', color: '#fff', fontSize: '0.95rem' }}>{m.drug_name}</span>
                  <span className="badge badge-verified">{m.status}</span>
                </div>
                <div style={{ fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
                  <strong>Dosage:</strong> {m.dosage} | <strong>Frequency:</strong> {m.frequency || 'N/A'}
                </div>
                {m.instructions && (
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                    Instructions: {m.instructions}
                  </div>
                )}
              </div>
            ))}
            {meds.length === 0 && (
              <div style={{ textAlign: 'center', padding: '20px', color: 'var(--text-muted)' }}>
                No active medications.
              </div>
            )}
          </div>
        </div>

        {/* Latest Lab Observations */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Activity size={18} color="#06b6d4" />
              Recent Laboratory Observations ({obs.length})
            </h3>
            <Link to={`/lab-trends/${patient.id}`} style={{ color: '#06b6d4', fontSize: '0.82rem', textDecoration: 'none' }}>
              View Trends &rarr;
            </Link>
          </div>

          <table className="data-table">
            <thead>
              <tr>
                <th>Test / LOINC</th>
                <th>Result</th>
                <th>Reference</th>
                <th>Flag</th>
              </tr>
            </thead>
            <tbody>
              {obs.slice(0, 6).map((o) => (
                <tr key={o.id}>
                  <td>
                    <div style={{ fontWeight: '600', color: '#fff' }}>{o.test_name}</div>
                    <div style={{ fontSize: '0.72rem', color: '#38bdf8', fontFamily: 'var(--font-mono)' }}>
                      LOINC: {o.loinc_code || 'Unmapped'}
                    </div>
                  </td>
                  <td>
                    <strong>{o.result_value}</strong> {o.units}
                  </td>
                  <td style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{o.reference_range || 'N/A'}</td>
                  <td>
                    <span
                      style={{
                        padding: '2px 6px',
                        borderRadius: '4px',
                        fontSize: '0.72rem',
                        fontWeight: '700',
                        background: o.abnormal_flag === 'High' ? 'rgba(244,63,94,0.2)' : 'rgba(16,185,129,0.2)',
                        color: o.abnormal_flag === 'High' ? '#fb7185' : '#34d399',
                      }}
                    >
                      {o.abnormal_flag || 'Normal'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

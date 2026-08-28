import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { Share2, ArrowLeft, Download, Copy, Check, Loader2, Code2, User, Clock, LineChart, Shield } from 'lucide-react';
import { getPatientFHIR, getPatient, getPatients } from '../services/api';

export default function FHIRExportPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [patients, setPatients] = useState([]);
  const [activePatientId, setActivePatientId] = useState(id || '');
  const [patient, setPatient] = useState(null);
  const [fhirBundle, setFhirBundle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const loadPatientsAndFHIR = async () => {
      try {
        const pList = await getPatients();
        setPatients(pList);
        const targetId = id || (pList.length > 0 ? String(pList[0].id) : '');
        setActivePatientId(targetId);

        if (targetId) {
          const [pData, bundleData] = await Promise.all([
            getPatient(targetId),
            getPatientFHIR(targetId),
          ]);
          setPatient(pData);
          setFhirBundle(bundleData);
        }
      } catch (err) {
        console.error('Failed to load FHIR bundle or patients', err);
      } finally {
        setLoading(false);
      }
    };
    loadPatientsAndFHIR();
  }, [id]);

  const handlePatientSwitch = (newId) => {
    setActivePatientId(newId);
    navigate(`/fhir-export/${newId}`);
  };

  const handleCopy = () => {
    if (fhirBundle) {
      navigator.clipboard.writeText(JSON.stringify(fhirBundle, null, 2));
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleDownload = () => {
    if (fhirBundle) {
      const dataStr = 'data:text/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(fhirBundle, null, 2));
      const downloadAnchor = document.createElement('a');
      downloadAnchor.setAttribute('href', dataStr);
      downloadAnchor.setAttribute('download', `fhir_bundle_${patient?.patient_id || activePatientId}.json`);
      document.body.appendChild(downloadAnchor);
      downloadAnchor.click();
      downloadAnchor.remove();
    }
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
          <span style={{ fontWeight: '700', fontSize: '0.9rem', color: '#fff' }}>Patient FHIR Record:</span>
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
          <Link to={`/insurance/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Shield size={14} /> Insurance
          </Link>
        </div>
      </div>

      <div className="card">
        <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Share2 size={22} color="#38bdf8" />
              HL7 FHIR R4 Bundle Export & Interoperability Feed
            </h3>
            <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Standardized FHIR R4 JSON representation for <strong>{patient?.first_name} {patient?.last_name}</strong> (MRN: {patient?.patient_id})
            </p>
          </div>

          <div style={{ display: 'flex', gap: '10px' }}>
            <button onClick={handleCopy} className="btn btn-secondary btn-sm">
              {copied ? <Check size={16} color="#34d399" /> : <Copy size={16} />}
              {copied ? 'Copied!' : 'Copy JSON'}
            </button>
            <button onClick={handleDownload} className="btn btn-primary btn-sm">
              <Download size={16} /> Download Bundle JSON
            </button>
          </div>
        </div>

        {/* Resource Breakdown Pills */}
        {fhirBundle && (
          <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', marginBottom: '16px' }}>
            <span className="badge badge-stored">Bundle Total: {fhirBundle.total || fhirBundle.entry?.length || 0} Entries</span>
            <span className="badge badge-verified">Patient (1)</span>
            <span className="badge badge-extracted">Observations</span>
            <span className="badge badge-classified">Encounters</span>
            <span className="badge badge-review">MedicationRequests</span>
            <span className="badge badge-ocr">Conditions & Coverage</span>
          </div>
        )}

        {/* FHIR JSON Interactive Code Block */}
        <div style={{ position: 'relative' }}>
          <pre
            className="code-block"
            style={{
              maxHeight: '520px',
              overflowY: 'auto',
              fontSize: '0.82rem',
              lineHeight: '1.5',
              padding: '16px',
              borderRadius: 'var(--radius-md)',
              background: '#090d16',
              border: '1px solid var(--border-subtle)',
            }}
          >
            {JSON.stringify(fhirBundle, null, 2)}
          </pre>
        </div>
      </div>
    </div>
  );
}

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  Share2,
  ArrowLeft,
  Download,
  Copy,
  Check,
  Loader2,
  Code2,
  User,
  Clock,
  LineChart,
  Shield,
  Search,
  ChevronRight,
} from 'lucide-react';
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
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    let isMounted = true;
    const loadPatientsAndFHIR = async () => {
      setLoading(true);
      try {
        const pList = await getPatients();
        if (!isMounted) return;
        setPatients(pList);

        if (id) {
          setActivePatientId(id);
          const [pData, bundleData] = await Promise.all([
            getPatient(id),
            getPatientFHIR(id),
          ]);
          if (!isMounted) return;
          setPatient(pData);
          setFhirBundle(bundleData);
        } else {
          setActivePatientId('');
          setPatient(null);
          setFhirBundle(null);
        }
      } catch (err) {
        console.error('Failed to load FHIR bundle or patients', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    loadPatientsAndFHIR();
    return () => {
      isMounted = false;
    };
  }, [id]);

  const handlePatientSwitch = (newId) => {
    if (newId) {
      navigate(`/fhir-export/${newId}`);
    } else {
      navigate('/fhir-export');
    }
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
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '60vh', gap: '12px' }}>
        <Loader2 size={36} className="animate-spin" color="#0ea5e9" />
        <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Generating HL7 FHIR R4 Bundle...</span>
      </div>
    );
  }

  // Case 1: No Patient selected (/fhir-export)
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
                <Share2 size={28} />
              </div>
              <div>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '800', color: '#fff', margin: 0 }}>
                  HL7 FHIR R4 Interoperability Export
                </h2>
                <p style={{ color: 'var(--text-secondary)', margin: '4px 0 0 0', fontSize: '0.88rem' }}>
                  Select a patient to generate standardized JSON collection bundles assembling Patient, Encounter, Condition, MedicationRequest, Observation, Procedure, AllergyIntolerance, Immunization, and Coverage resources.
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
                    <Share2 size={18} />
                  </div>
                </div>

                <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <div><strong>DOB:</strong> {p.date_of_birth || 'N/A'} ({p.gender || 'Unknown'})</div>
                  <div><strong>Physician:</strong> {p.primary_physician || 'Unassigned'}</div>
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
                <span>Generate FHIR R4 Bundle</span>
                <ChevronRight size={14} />
              </button>
            </div>
          ))}
        </div>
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
          <Link to={`/lab-trends/${activePatientId}`} className="btn btn-secondary btn-sm">
            <LineChart size={14} /> Lab Trends
          </Link>
          <Link to={`/insurance/${activePatientId}`} className="btn btn-secondary btn-sm">
            <Shield size={14} /> Insurance
          </Link>
        </div>
      </div>

      {/* Action Header */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h3 style={{ margin: 0, fontSize: '1.2rem', display: 'flex', alignItems: 'center', gap: '8px', color: '#fff' }}>
              <Code2 size={20} color="#0ea5e9" />
              HL7 FHIR R4 Bundle Generator
            </h3>
            <p style={{ margin: '4px 0 0 0', fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
              Standardized collection for <strong>{patient?.first_name} {patient?.last_name}</strong> (MRN: {patient?.patient_id || activePatientId}) · {fhirBundle?.entry?.length || 0} Embedded Resources
            </p>
          </div>

          <div style={{ display: 'flex', gap: '10px' }}>
            <button onClick={handleCopy} className="btn btn-secondary btn-sm">
              {copied ? <Check size={14} color="#10b981" /> : <Copy size={14} />}
              {copied ? 'Copied JSON' : 'Copy JSON'}
            </button>
            <button onClick={handleDownload} className="btn btn-primary btn-sm">
              <Download size={14} />
              Download FHIR Bundle (.json)
            </button>
          </div>
        </div>
      </div>

      {/* JSON Viewer */}
      <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
        <div style={{ padding: '12px 18px', background: 'var(--bg-secondary)', borderBottom: '1px solid var(--border-color)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem', color: '#38bdf8' }}>
            application/fhir+json · FHIR R4 (4.0.1) Compliant
          </span>
          <span className="badge badge-verified">
            Type: {fhirBundle?.type || 'collection'}
          </span>
        </div>
        <pre
          style={{
            margin: 0,
            padding: '20px',
            background: '#090d16',
            color: '#e2e8f0',
            fontFamily: 'var(--font-mono)',
            fontSize: '0.82rem',
            lineHeight: 1.5,
            maxHeight: '650px',
            overflowY: 'auto',
          }}
        >
          {fhirBundle ? JSON.stringify(fhirBundle, null, 2) : '// No FHIR bundle data available'}
        </pre>
      </div>
    </div>
  );
}

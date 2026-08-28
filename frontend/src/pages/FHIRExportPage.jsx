import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Share2, ArrowLeft, Download, Copy, Check, Loader2, Code2 } from 'lucide-react';
import { getPatientFHIR, getPatient } from '../services/api';

export default function FHIRExportPage() {
  const { id } = useParams();
  const [patient, setPatient] = useState(null);
  const [fhirBundle, setFhirBundle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const loadFHIR = async () => {
      try {
        const [pData, bundleData] = await Promise.all([
          getPatient(id),
          getPatientFHIR(id),
        ]);
        setPatient(pData);
        setFhirBundle(bundleData);
      } catch (err) {
        console.error('Failed to load FHIR bundle', err);
      } finally {
        setLoading(false);
      }
    };
    loadFHIR();
  }, [id]);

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
      downloadAnchor.setAttribute('download', `fhir_bundle_${patient?.patient_id || id}.json`);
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
      <div className="card">
        <div className="card-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
            <Link to={`/patients/${id}`} className="btn btn-secondary btn-sm">
              <ArrowLeft size={16} /> Patient Chart
            </Link>
            <div>
              <h3 className="card-title">
                <Share2 size={22} color="#38bdf8" />
                HL7 FHIR R4 Bundle Export & Interoperability Feed
              </h3>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                Standardized FHIR R4 JSON representation for <strong>{patient?.first_name} {patient?.last_name}</strong> (MRN: {patient?.patient_id})
              </p>
            </div>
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
          <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', marginBottom: '16px' }}>
            <span className="badge badge-stored">Bundle Total: {fhirBundle.total} Entries</span>
            <span className="badge badge-verified">Patient (1)</span>
            <span className="badge badge-extracted">Observations</span>
            <span className="badge badge-classified">Encounters</span>
            <span className="badge badge-review">MedicationRequests</span>
            <span className="badge badge-ocr">Coverage</span>
          </div>
        )}

        {/* JSON Code Viewer */}
        <pre className="code-block" style={{ maxHeight: '600px', overflowY: 'auto' }}>
          {JSON.stringify(fhirBundle, null, 2)}
        </pre>
      </div>
    </div>
  );
}

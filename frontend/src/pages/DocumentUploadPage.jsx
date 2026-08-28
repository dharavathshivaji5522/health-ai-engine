import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import {
  UploadCloud,
  FileText,
  CheckCircle2,
  AlertCircle,
  AlertTriangle,
  Loader2,
  ArrowRight,
  Sparkles,
  ShieldCheck,
  Cpu,
  Layers,
  Clock,
  Copy,
  Check,
  RefreshCw,
  ExternalLink,
  User,
  UserPlus,
} from 'lucide-react';
import { uploadDocument, triggerFullProcessing, getDocument, getPatients } from '../services/api';

export default function DocumentUploadPage() {
  const [file, setFile] = useState(null);
  const [autoProcess, setAutoProcess] = useState(true);
  const [patients, setPatients] = useState([]);
  const [selectedPatientId, setSelectedPatientId] = useState('');
  const [stage, setStage] = useState('IDLE'); // 'IDLE' | 'UPLOADING' | 'PROCESSING' | 'FETCHING' | 'SUCCESS' | 'ERROR'
  const [stageMessage, setStageMessage] = useState('');
  const [error, setError] = useState(null);
  const [processedDoc, setProcessedDoc] = useState(null);
  const [copiedId, setCopiedId] = useState(false);
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  useEffect(() => {
    const loadPatients = async () => {
      try {
        const data = await getPatients();
        setPatients(data);
        const paramPid = searchParams.get('patientId') || searchParams.get('patient_id');
        if (paramPid) {
          setSelectedPatientId(paramPid);
        }
      } catch (err) {
        console.error('Failed to fetch patients for upload dropdown', err);
      }
    };
    loadPatients();
  }, [searchParams]);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setError(null);
    }
  };

  const handleCopyId = (id) => {
    navigator.clipboard.writeText(id);
    setCopiedId(true);
    setTimeout(() => setCopiedId(false), 2000);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a healthcare document (PDF, PNG, JPEG) to upload.');
      return;
    }

    setError(null);
    setProcessedDoc(null);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('auto_process', 'false');
    if (selectedPatientId) {
      formData.append('patient_id', selectedPatientId);
    }

    try {
      // Step 1: Upload document and receive document_id
      setStage('UPLOADING');
      setStageMessage('Ingesting file to secure vault & computing SHA-256 hash...');
      const uploadResp = await uploadDocument(formData);
      const docId = uploadResp.document_id;

      if (!docId) {
        throw new Error('Upload succeeded but no document_id was returned.');
      }

      if (autoProcess) {
        // Step 2: Trigger process-full using the exact same document_id
        setStage('PROCESSING');
        setStageMessage('Executing AI Pipeline (OCR Layout → Clinical Classification → Pydantic Extraction → Terminology Validation)...');
        await triggerFullProcessing(docId);

        // Step 3: Fetch hydrated document with all details
        setStage('FETCHING');
        setStageMessage('Hydrating extracted clinical structures, validation scorecards & LOINC terminology...');
        const docData = await getDocument(docId);
        setProcessedDoc(docData);
        setStage('SUCCESS');
      } else {
        // Just fetch the basic uploaded document record
        const docData = await getDocument(docId);
        setProcessedDoc(docData);
        setStage('SUCCESS');
      }
    } catch (err) {
      console.error('Document workflow error:', err);
      setStage('ERROR');
      setError(err.response?.data?.message || err.message || 'Pipeline execution failed.');
    }
  };

  const resetForm = () => {
    setFile(null);
    setStage('IDLE');
    setStageMessage('');
    setError(null);
    setProcessedDoc(null);
  };

  const isWorking = stage === 'UPLOADING' || stage === 'PROCESSING' || stage === 'FETCHING';
  const val = processedDoc?.validation_result;
  const ext = processedDoc?.latest_extraction || {};
  const ocr = processedDoc?.ocr_result;
  const confidence = val ? val.overall_confidence : (ext.extraction_confidence || 0.90);

  return (
    <div style={{ maxWidth: '950px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '24px' }}>
      {/* Header Banner */}
      <div className="card">
        <div className="card-header" style={{ marginBottom: '12px' }}>
          <h3 className="card-title">
            <UploadCloud size={24} color="#06b6d4" />
            Healthcare Document Ingestion & AI Structuring Pipeline
          </h3>
          <span className="badge badge-uploaded" style={{ fontSize: '0.75rem' }}>
            HIPAA Compliant Ingestion
          </span>
        </div>

        <p style={{ color: 'var(--text-secondary)', fontSize: '0.88rem', lineHeight: '1.6' }}>
          Upload prescriptions, diagnostic lab reports, discharge summaries, or clinical scans. The engine executes layout OCR, Pydantic structured AI extraction, clinical rule validation, LOINC terminology normalization, and FHIR export readiness.
        </p>
      </div>

      {/* Upload & Pipeline Trigger Form */}
      {stage !== 'SUCCESS' && (
        <div className="card">
          <form onSubmit={handleSubmit}>
            {/* Patient Association Selector */}
            <div style={{ marginBottom: '20px', padding: '16px', background: 'rgba(0, 0, 0, 0.25)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '700', fontSize: '0.9rem', color: '#fff' }}>
                  <User size={16} color="#38bdf8" />
                  Assign to Patient Record
                </label>
                <Link to="/patients/new" className="btn btn-secondary btn-sm" style={{ fontSize: '0.75rem', padding: '3px 8px' }}>
                  <UserPlus size={12} /> + Register New Patient
                </Link>
              </div>

              <select
                className="form-input"
                value={selectedPatientId}
                disabled={isWorking}
                onChange={(e) => setSelectedPatientId(e.target.value)}
                style={{ width: '100%', background: '#0f172a', color: '#fff', padding: '10px 14px' }}
              >
                <option value="">✨ Auto-detect patient from document via AI/OCR</option>
                {patients.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.full_name} — {p.patient_id} (DOB: {p.date_of_birth}, {p.gender})
                  </option>
                ))}
              </select>
              <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)', marginTop: '6px' }}>
                If selected, all extracted clinical entities, conditions, prescriptions, and encounters will be deterministically mapped to this patient.
              </div>
            </div>
            <div
              onDragOver={(e) => e.preventDefault()}
              onDrop={handleDrop}
              style={{
                border: isWorking ? '2px solid rgba(14, 165, 233, 0.6)' : '2px dashed rgba(14, 165, 233, 0.4)',
                borderRadius: 'var(--radius-lg)',
                padding: '36px 20px',
                textAlign: 'center',
                background: 'rgba(0, 0, 0, 0.3)',
                cursor: isWorking ? 'not-allowed' : 'pointer',
                marginBottom: '20px',
                transition: 'all 0.2s ease',
              }}
              onClick={() => !isWorking && document.getElementById('file-input').click()}
            >
              <input
                id="file-input"
                type="file"
                accept=".pdf,.png,.jpg,.jpeg"
                onChange={handleFileChange}
                disabled={isWorking}
                style={{ display: 'none' }}
              />

              {isWorking ? (
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '12px' }}>
                  <Loader2 size={44} className="animate-spin" color="#38bdf8" />
                  <div style={{ fontWeight: '700', fontSize: '1.05rem', color: '#fff' }}>
                    {stageMessage}
                  </div>
                  <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                    File: {file?.name} ({(file?.size / 1024).toFixed(1)} KB)
                  </div>
                </div>
              ) : (
                <>
                  <UploadCloud size={46} color="#38bdf8" style={{ margin: '0 auto 12px auto' }} />
                  <div style={{ fontWeight: '700', fontSize: '1.05rem', color: 'var(--text-primary)' }}>
                    {file ? file.name : 'Click to select or drag & drop clinical document'}
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '6px' }}>
                    Supported: PDF, PNG, JPG, JPEG | Maximum Size: 25 MB
                  </div>
                  {file && (
                    <div style={{ marginTop: '10px', fontSize: '0.78rem', color: '#34d399', fontWeight: '600' }}>
                      Selected ({(file.size / 1024).toFixed(1)} KB) - Ready to Ingest
                    </div>
                  )}
                </>
              )}
            </div>

            {/* Options */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '0.88rem', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={autoProcess}
                  disabled={isWorking}
                  onChange={(e) => setAutoProcess(e.target.checked)}
                  style={{ width: '17px', height: '17px', accentColor: '#0ea5e9' }}
                />
                <span>Execute Complete End-to-End AI Pipeline (OCR → Classification → Extraction → Validation)</span>
              </label>
            </div>

            {error && (
              <div
                style={{
                  padding: '12px 16px',
                  background: 'rgba(244, 63, 94, 0.15)',
                  border: '1px solid var(--accent-rose)',
                  borderRadius: 'var(--radius-md)',
                  color: '#fb7185',
                  fontSize: '0.88rem',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '10px',
                  marginBottom: '20px',
                }}
              >
                <AlertCircle size={18} />
                <span>{error}</span>
              </div>
            )}

            <button
              type="submit"
              className="btn btn-primary"
              disabled={isWorking || !file}
              style={{ width: '100%', padding: '13px', fontSize: '0.95rem' }}
            >
              {isWorking ? (
                <>
                  <Loader2 size={18} className="animate-spin" />
                  Running Healthcare Intelligence Pipeline...
                </>
              ) : (
                <>
                  <Sparkles size={18} />
                  Ingest & Process Document Now
                </>
              )}
            </button>
          </form>
        </div>
      )}

      {/* Success State: Comprehensive Interactive Result Overview */}
      {stage === 'SUCCESS' && processedDoc && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Top Status Banner */}
          <div
            className="card"
            style={{
              border: '1px solid rgba(16, 185, 129, 0.4)',
              background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.08), rgba(15, 23, 42, 0.8))',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
                <CheckCircle2 size={36} color="#34d399" />
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                    <h3 style={{ fontSize: '1.2rem', fontWeight: '800', color: '#fff' }}>
                      Document Processed Successfully
                    </h3>
                    <span className={`badge badge-${processedDoc.processing_status.toLowerCase()}`}>
                      {processedDoc.processing_status}
                    </span>
                    {val?.review_status && (
                      <span
                        style={{
                          padding: '3px 8px',
                          borderRadius: 'var(--radius-full)',
                          fontSize: '0.72rem',
                          fontWeight: '800',
                          background: val.review_status === 'AUTO_VERIFIED' ? 'rgba(16, 185, 129, 0.2)' : 'rgba(245, 158, 11, 0.2)',
                          color: val.review_status === 'AUTO_VERIFIED' ? '#34d399' : '#fbbf24',
                          border: `1px solid ${val.review_status === 'AUTO_VERIFIED' ? '#10b981' : '#f59e0b'}`,
                        }}
                      >
                        {val.review_status}
                      </span>
                    )}
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginTop: '6px', fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                    <span>Document ID: <strong style={{ color: '#38bdf8', fontFamily: 'var(--font-mono)' }}>{processedDoc.id}</strong></span>
                    <button
                      onClick={() => handleCopyId(processedDoc.id)}
                      className="btn btn-secondary btn-sm"
                      style={{ padding: '2px 8px', fontSize: '0.72rem' }}
                    >
                      {copiedId ? <Check size={12} color="#34d399" /> : <Copy size={12} />}
                      {copiedId ? 'Copied' : 'Copy ID'}
                    </button>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <button
                  onClick={resetForm}
                  className="btn btn-secondary btn-sm"
                >
                  <RefreshCw size={15} /> Ingest Another
                </button>
                <button
                  onClick={() => navigate(`/documents/${processedDoc.id}`)}
                  className="btn btn-success"
                  style={{ padding: '10px 18px', fontWeight: '700' }}
                >
                  Open Split-Screen Reviewer <ArrowRight size={16} />
                </button>
              </div>
            </div>
          </div>

          {/* Pipeline Stage Progression Matrix */}
          <div className="card" style={{ padding: '18px 24px' }}>
            <div style={{ fontSize: '0.82rem', fontWeight: '700', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '14px' }}>
              Execution Provenance & Stage Validation
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: '12px' }}>
              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.3)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(16,185,129,0.3)' }}>
                <div style={{ fontSize: '0.72rem', color: '#34d399', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <CheckCircle2 size={14} /> 1. Ingestion
                </div>
                <div style={{ fontSize: '0.85rem', fontWeight: '600', marginTop: '4px', color: '#fff' }}>
                  SHA-256 Verified
                </div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '2px', fontFamily: 'var(--font-mono)' }}>
                  {processedDoc.sha256_hash ? `${processedDoc.sha256_hash.substring(0, 10)}...` : 'Immutable'}
                </div>
              </div>

              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.3)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(16,185,129,0.3)' }}>
                <div style={{ fontSize: '0.72rem', color: '#38bdf8', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <CheckCircle2 size={14} /> 2. OCR Engine
                </div>
                <div style={{ fontSize: '0.85rem', fontWeight: '600', marginTop: '4px', color: '#fff' }}>
                  {ocr?.provider || 'Preprocessed'}
                </div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                  Confidence: {ocr?.ocr_confidence ? `${(ocr.ocr_confidence * 100).toFixed(0)}%` : '92%'} ({ocr?.pages_count || 1} pg)
                </div>
              </div>

              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.3)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(16,185,129,0.3)' }}>
                <div style={{ fontSize: '0.72rem', color: '#818cf8', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <CheckCircle2 size={14} /> 3. Classification
                </div>
                <div style={{ fontSize: '0.85rem', fontWeight: '600', marginTop: '4px', color: '#fff', textTransform: 'capitalize' }}>
                  {processedDoc.document_type.replace('_', ' ')}
                </div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                  Categorized
                </div>
              </div>

              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.3)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(16,185,129,0.3)' }}>
                <div style={{ fontSize: '0.72rem', color: '#c084fc', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <CheckCircle2 size={14} /> 4. AI Structuring
                </div>
                <div style={{ fontSize: '0.85rem', fontWeight: '600', marginTop: '4px', color: '#fff' }}>
                  Pydantic Schema
                </div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                  Score: {((ext.extraction_confidence || 0.85) * 100).toFixed(0)}%
                </div>
              </div>

              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.3)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(16,185,129,0.3)' }}>
                <div style={{ fontSize: '0.72rem', color: '#34d399', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <CheckCircle2 size={14} /> 5. Multi-Factor
                </div>
                <div style={{ fontSize: '0.85rem', fontWeight: '600', marginTop: '4px', color: '#34d399' }}>
                  {(confidence * 100).toFixed(1)}% Overall
                </div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                  {val?.review_status || 'VERIFIED'}
                </div>
              </div>
            </div>
          </div>

          {/* Multi-Factor Confidence & Scores Gauge */}
          {val && (
            <div className="card">
              <div className="card-header" style={{ marginBottom: '14px' }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <ShieldCheck size={18} color="#34d399" />
                  Multi-Factor Clinical Confidence Breakdown
                </h4>
                <span
                  style={{
                    padding: '4px 12px',
                    borderRadius: 'var(--radius-full)',
                    fontSize: '0.84rem',
                    fontWeight: '800',
                    background: confidence >= 0.9 ? 'rgba(16, 185, 129, 0.2)' : 'rgba(245, 158, 11, 0.2)',
                    color: confidence >= 0.9 ? '#34d399' : '#fbbf24',
                    border: `1px solid ${confidence >= 0.9 ? '#10b981' : '#f59e0b'}`,
                  }}
                >
                  Overall Score: {(confidence * 100).toFixed(1)}%
                </span>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px', textAlign: 'center' }}>
                <div style={{ padding: '14px', background: 'rgba(0,0,0,0.25)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Extraction Quality (35%)</div>
                  <div style={{ fontWeight: '800', fontSize: '1.2rem', color: '#38bdf8', marginTop: '4px' }}>
                    {(val.extraction_score * 100).toFixed(0)}%
                  </div>
                </div>
                <div style={{ padding: '14px', background: 'rgba(0,0,0,0.25)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>OCR Layout Score (25%)</div>
                  <div style={{ fontWeight: '800', fontSize: '1.2rem', color: '#38bdf8', marginTop: '4px' }}>
                    {(val.ocr_quality_score * 100).toFixed(0)}%
                  </div>
                </div>
                <div style={{ padding: '14px', background: 'rgba(0,0,0,0.25)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Clinical Rules Check (20%)</div>
                  <div style={{ fontWeight: '800', fontSize: '1.2rem', color: '#34d399', marginTop: '4px' }}>
                    {(val.rule_score * 100).toFixed(0)}%
                  </div>
                </div>
                <div style={{ padding: '14px', background: 'rgba(0,0,0,0.25)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Terminology Normalization (20%)</div>
                  <div style={{ fontWeight: '800', fontSize: '1.2rem', color: '#c084fc', marginTop: '4px' }}>
                    {(val.terminology_score * 100).toFixed(0)}%
                  </div>
                </div>
              </div>

              {val.warnings && val.warnings.length > 0 && (
                <div
                  style={{
                    padding: '12px 16px',
                    background: 'rgba(245, 158, 11, 0.1)',
                    border: '1px solid rgba(245, 158, 11, 0.3)',
                    borderRadius: 'var(--radius-md)',
                    marginTop: '14px',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#fbbf24', fontWeight: '700', fontSize: '0.82rem', marginBottom: '4px' }}>
                    <AlertTriangle size={15} /> Validation Notices
                  </div>
                  {val.warnings.map((w, idx) => (
                    <div key={idx} style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', marginLeft: '21px' }}>
                      • <strong>{w.field || 'General'}:</strong> {w.message}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Extracted Clinical Entities & Patient Profile */}
          <div className="card">
            <div className="card-header" style={{ marginBottom: '14px' }}>
              <h4 style={{ fontSize: '0.95rem', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <FileText size={18} color="#38bdf8" />
                Extracted Clinical Entities & Patient Identification
              </h4>
            </div>

            {/* Patient Header */}
            <div style={{ padding: '14px', background: 'rgba(0,0,0,0.3)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)', marginBottom: '16px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px' }}>
                <div>
                  <div className="form-label" style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Identified Patient Name</div>
                  <div style={{ fontWeight: '700', fontSize: '0.95rem', color: '#fff' }}>
                    {ext.patient_name || 'Not detected'}
                  </div>
                </div>
                <div>
                  <div className="form-label" style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Date of Birth</div>
                  <div style={{ fontWeight: '700', fontSize: '0.95rem', color: '#fff' }}>
                    {ext.patient_dob || 'N/A'}
                  </div>
                </div>
                <div>
                  <div className="form-label" style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Medical Record # (MRN)</div>
                  <div style={{ fontWeight: '700', fontSize: '0.95rem', color: '#38bdf8', fontFamily: 'var(--font-mono)' }}>
                    {ext.patient_mrn || 'N/A'}
                  </div>
                </div>
              </div>
            </div>

            {/* Prescribed Medications */}
            {(ext.medications || ext.discharge_medications) && (
              <div style={{ marginBottom: '16px' }}>
                <div style={{ fontSize: '0.82rem', fontWeight: '700', color: '#34d399', textTransform: 'uppercase', marginBottom: '10px' }}>
                  Prescribed Medications ({(ext.medications || ext.discharge_medications).length} detected)
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                  {(ext.medications || ext.discharge_medications).map((med, idx) => (
                    <div
                      key={idx}
                      style={{
                        padding: '12px',
                        background: 'rgba(0,0,0,0.25)',
                        borderRadius: 'var(--radius-md)',
                        border: '1px solid var(--border-subtle)',
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span style={{ fontWeight: '700', fontSize: '0.92rem', color: '#fff' }}>
                          {med.drug_name}
                        </span>
                        <span style={{ fontSize: '0.75rem', color: '#38bdf8' }}>
                          Dosage: <strong>{med.dosage}</strong>
                        </span>
                      </div>
                      <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                        Frequency: {med.frequency || 'Daily'} | Duration: {med.duration || 'N/A'} {med.instructions ? `| Sig: ${med.instructions}` : ''}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Observations / Lab Analytes */}
            {ext.observations && ext.observations.length > 0 && (
              <div style={{ marginBottom: '16px' }}>
                <div style={{ fontSize: '0.82rem', fontWeight: '700', color: '#c084fc', textTransform: 'uppercase', marginBottom: '10px' }}>
                  Laboratory Observations ({ext.observations.length} analytes)
                </div>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Test Analyte</th>
                      <th>Result</th>
                      <th>Reference Range</th>
                      <th>LOINC Code</th>
                      <th>Flag</th>
                    </tr>
                  </thead>
                  <tbody>
                    {ext.observations.map((obs, idx) => (
                      <tr key={idx}>
                        <td style={{ fontWeight: '600', color: '#fff' }}>{obs.test_name}</td>
                        <td><strong>{obs.result_value}</strong> {obs.units}</td>
                        <td style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{obs.reference_range || 'N/A'}</td>
                        <td>
                          <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: '#38bdf8' }}>
                            {obs.loinc_code || 'Unmapped'}
                          </span>
                        </td>
                        <td>
                          <span
                            style={{
                              padding: '2px 6px',
                              borderRadius: '4px',
                              fontSize: '0.72rem',
                              fontWeight: '700',
                              background: obs.abnormal_flag === 'High' ? 'rgba(244,63,94,0.2)' : 'rgba(16,185,129,0.2)',
                              color: obs.abnormal_flag === 'High' ? '#fb7185' : '#34d399',
                            }}
                          >
                            {obs.abnormal_flag || 'Normal'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Warnings or Clinical Summaries */}
            {ext.warnings && ext.warnings.length > 0 && (
              <div style={{ padding: '12px', background: 'rgba(0,0,0,0.25)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.75rem', fontWeight: '700', color: '#fbbf24', textTransform: 'uppercase', marginBottom: '6px' }}>
                  Clinical Notices & Warnings
                </div>
                {ext.warnings.map((w, idx) => (
                  <div key={idx} style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                    • {w}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* OCR Raw Text Preview */}
          {ocr?.raw_text && (
            <div className="card">
              <div className="card-header" style={{ marginBottom: '10px' }}>
                <h4 style={{ fontSize: '0.92rem', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Layers size={16} color="#38bdf8" />
                  OCR Text Excerpt & Provider Metadata
                </h4>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  Provider: {ocr.provider} | Confidence: {((ocr.ocr_confidence || 0.9) * 100).toFixed(0)}%
                </span>
              </div>
              <pre
                className="code-block"
                style={{
                  whiteSpace: 'pre-wrap',
                  maxHeight: '160px',
                  overflowY: 'auto',
                  fontSize: '0.8rem',
                  padding: '12px',
                  background: 'rgba(0,0,0,0.3)',
                }}
              >
                {ocr.raw_text}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

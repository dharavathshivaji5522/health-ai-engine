import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  FileText,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Edit3,
  Save,
  ArrowLeft,
  Loader2,
  ExternalLink,
  ShieldCheck,
  Tag,
  Clock,
  Layers,
  Sparkles,
  RefreshCw,
  Copy,
  Check,
  FileSpreadsheet,
  Share2,
} from 'lucide-react';
import { getDocument, submitReviewDecision, triggerFullProcessing } from '../services/api';

export default function DocumentDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [doc, setDoc] = useState(null);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('structured'); // 'structured' | 'ocr' | 'validation' | 'raw_json'
  const [isEditing, setIsEditing] = useState(false);
  const [editableData, setEditableData] = useState({});
  const [reviewerNotes, setReviewerNotes] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [copiedJson, setCopiedJson] = useState(false);

  useEffect(() => {
    loadDocument();
  }, [id]);

  const loadDocument = async () => {
    setLoading(true);
    try {
      const data = await getDocument(id);
      setDoc(data);
      setEditableData(data.latest_extraction || {});
      setError(null);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load document.');
    } finally {
      setLoading(false);
    }
  };

  const handleRunPipeline = async () => {
    setProcessing(true);
    try {
      await triggerFullProcessing(id);
      await loadDocument();
    } catch (err) {
      alert('Pipeline execution failed: ' + (err.response?.data?.message || err.message));
    } finally {
      setProcessing(false);
    }
  };

  const handleReviewAction = async (action) => {
    setSubmitting(true);
    try {
      await submitReviewDecision(id, {
        action,
        reviewer: 'Dr. Clinician Reviewer',
        reviewer_notes: reviewerNotes || `Action: ${action}`,
        edited_data: action === 'EDITED' ? editableData : undefined,
      });
      await loadDocument();
      setIsEditing(false);
    } catch (err) {
      alert('Review action failed: ' + (err.response?.data?.message || err.message));
    } finally {
      setSubmitting(false);
    }
  };

  const handleCopyJson = () => {
    navigator.clipboard.writeText(JSON.stringify(doc?.latest_extraction || {}, null, 2));
    setCopiedJson(true);
    setTimeout(() => setCopiedJson(false), 2000);
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '60vh', gap: '14px' }}>
        <Loader2 size={36} className="animate-spin" color="#0ea5e9" />
        <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
          Retrieving Document & Clinical Extractions...
        </div>
      </div>
    );
  }

  if (error || !doc) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '40px', maxWidth: '600px', margin: '40px auto' }}>
        <AlertTriangle size={38} color="#f43f5e" style={{ margin: '0 auto 12px auto' }} />
        <h3 style={{ fontSize: '1.2rem', fontWeight: '700' }}>Document Not Found</h3>
        <p style={{ color: 'var(--text-muted)', marginBottom: '20px', fontSize: '0.9rem' }}>
          {error || 'Unable to retrieve the requested document record.'}
        </p>
        <button onClick={() => navigate('/documents')} className="btn btn-secondary">
          <ArrowLeft size={16} /> Back to Document Registry
        </button>
      </div>
    );
  }

  const val = doc.validation_result;
  const ext = doc.latest_extraction || {};
  const ocr = doc.ocr_result;
  const confidence = val ? val.overall_confidence : (ext.extraction_confidence || 0.90);
  const isVerified = doc.processing_status === 'VERIFIED' || val?.review_status === 'AUTO_VERIFIED' || val?.review_status === 'HUMAN_VERIFIED';

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '18px', minHeight: 'calc(100vh - 110px)' }}>
      {/* Top Navigation & Status Bar */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          background: 'var(--bg-card)',
          padding: '14px 20px',
          borderRadius: 'var(--radius-md)',
          border: '1px solid var(--border-subtle)',
          flexWrap: 'wrap',
          gap: '12px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          <button onClick={() => navigate(-1)} className="btn btn-secondary btn-sm">
            <ArrowLeft size={15} /> Back
          </button>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
              <h3 style={{ fontSize: '1.1rem', fontWeight: '800' }}>{doc.filename}</h3>
              <span className={`badge badge-${doc.processing_status.toLowerCase()}`}>
                {doc.processing_status}
              </span>
              <span
                style={{
                  padding: '2px 8px',
                  borderRadius: '4px',
                  fontSize: '0.72rem',
                  fontWeight: '700',
                  background: 'rgba(99, 102, 241, 0.15)',
                  color: '#818cf8',
                  border: '1px solid rgba(99, 102, 241, 0.3)',
                  textTransform: 'uppercase',
                }}
              >
                {doc.document_type.replace('_', ' ')}
              </span>
              {val?.review_status && (
                <span
                  style={{
                    padding: '2px 8px',
                    borderRadius: 'var(--radius-full)',
                    fontSize: '0.72rem',
                    fontWeight: '800',
                    background: isVerified ? 'rgba(16, 185, 129, 0.2)' : 'rgba(245, 158, 11, 0.2)',
                    color: isVerified ? '#34d399' : '#fbbf24',
                    border: `1px solid ${isVerified ? '#10b981' : '#f59e0b'}`,
                  }}
                >
                  {val.review_status}
                </span>
              )}
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '2px' }}>
              UUID: <span style={{ color: '#38bdf8', fontFamily: 'var(--font-mono)' }}>{doc.id}</span> | SHA-256: {doc.sha256_hash?.substring(0, 14)}... | Ingested: {new Date(doc.uploaded_at).toLocaleString()}
            </div>
          </div>
        </div>

        {/* Action Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          {/* Re-process / Run pipeline button */}
          <button
            onClick={handleRunPipeline}
            disabled={processing}
            className="btn btn-secondary btn-sm"
            title="Execute Full AI Pipeline"
          >
            {processing ? (
              <>
                <Loader2 size={14} className="animate-spin" /> Processing...
              </>
            ) : (
              <>
                <Sparkles size={14} color="#38bdf8" /> Run Full AI Pipeline
              </>
            )}
          </button>

          {/* FHIR Export link */}
          {doc.patient_id && (
            <Link to={`/fhir-export/${doc.patient_id}`} className="btn btn-secondary btn-sm">
              <Share2 size={14} /> FHIR Bundle
            </Link>
          )}

          {/* Review actions */}
          {!isVerified ? (
            <>
              <button
                onClick={() => setIsEditing(!isEditing)}
                className={`btn btn-sm ${isEditing ? 'btn-primary' : 'btn-secondary'}`}
              >
                <Edit3 size={14} /> {isEditing ? 'Cancel Edit' : 'Edit Fields'}
              </button>
              {isEditing && (
                <button
                  onClick={() => handleReviewAction('EDITED')}
                  disabled={submitting}
                  className="btn btn-primary btn-sm"
                >
                  <Save size={14} /> Save & Approve
                </button>
              )}
              <button
                onClick={() => handleReviewAction('APPROVED')}
                disabled={submitting}
                className="btn btn-success btn-sm"
              >
                <CheckCircle2 size={14} /> Approve Record
              </button>
              <button
                onClick={() => handleReviewAction('REJECTED')}
                disabled={submitting}
                className="btn btn-danger btn-sm"
              >
                <XCircle size={14} /> Reject
              </button>
            </>
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#34d399', fontSize: '0.84rem', fontWeight: '700', padding: '4px 10px', background: 'rgba(16,185,129,0.1)', borderRadius: 'var(--radius-sm)', border: '1px solid rgba(16,185,129,0.3)' }}>
              <ShieldCheck size={16} /> Clinically Verified & Stored
            </div>
          )}
        </div>
      </div>

      {/* Split View Container */}
      <div className="split-view-container" style={{ flex: 1, minHeight: '620px' }}>
        {/* Left Pane: Original Document Viewer */}
        <div className="viewer-pane">
          <div className="pane-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '700', fontSize: '0.88rem' }}>
              <FileText size={16} color="#38bdf8" />
              <span>Original Source Document (Provenance View)</span>
            </div>
            <a
              href={`/api/documents/${doc.id}/raw-file`}
              target="_blank"
              rel="noreferrer"
              style={{ color: '#38bdf8', fontSize: '0.78rem', display: 'flex', alignItems: 'center', gap: '4px', textDecoration: 'none' }}
            >
              Raw File <ExternalLink size={12} />
            </a>
          </div>

          <div className="pane-content" style={{ padding: 0, background: '#020617', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            {doc.mime_type === 'application/pdf' ? (
              <iframe
                src={`/api/documents/${doc.id}/raw-file#toolbar=0`}
                title="Document Preview"
                style={{ width: '100%', height: '100%', border: 'none', minHeight: '580px' }}
              />
            ) : (
              <div style={{ padding: '20px', textAlign: 'center', width: '100%' }}>
                <img
                  src={`/api/documents/${doc.id}/raw-file`}
                  alt="Scanned Clinical Document"
                  style={{ maxWidth: '100%', maxHeight: '560px', objectFit: 'contain', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}
                />
              </div>
            )}
          </div>
        </div>

        {/* Right Pane: Structured AI Extraction & Scorecard */}
        <div className="viewer-pane">
          <div className="pane-header" style={{ flexWrap: 'wrap', gap: '8px' }}>
            {/* Tab Navigation */}
            <div style={{ display: 'flex', gap: '6px' }}>
              <button
                onClick={() => setActiveTab('structured')}
                className={`btn btn-sm ${activeTab === 'structured' ? 'btn-primary' : 'btn-secondary'}`}
              >
                <Sparkles size={13} /> Structured Data
              </button>
              <button
                onClick={() => setActiveTab('ocr')}
                className={`btn btn-sm ${activeTab === 'ocr' ? 'btn-primary' : 'btn-secondary'}`}
              >
                <FileText size={13} /> OCR Layout
              </button>
              <button
                onClick={() => setActiveTab('validation')}
                className={`btn btn-sm ${activeTab === 'validation' ? 'btn-primary' : 'btn-secondary'}`}
              >
                <ShieldCheck size={13} /> Scorecard
              </button>
              <button
                onClick={() => setActiveTab('raw_json')}
                className={`btn btn-sm ${activeTab === 'raw_json' ? 'btn-primary' : 'btn-secondary'}`}
              >
                <Layers size={13} /> JSON
              </button>
            </div>

            {/* Confidence Score Pill */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Multi-Factor:</span>
              <span
                style={{
                  padding: '3px 9px',
                  borderRadius: 'var(--radius-full)',
                  fontSize: '0.78rem',
                  fontWeight: '800',
                  background: confidence >= 0.9 ? 'rgba(16, 185, 129, 0.2)' : 'rgba(245, 158, 11, 0.2)',
                  color: confidence >= 0.9 ? '#34d399' : '#fbbf24',
                  border: `1px solid ${confidence >= 0.9 ? '#10b981' : '#f59e0b'}`,
                }}
              >
                {(confidence * 100).toFixed(1)}%
              </span>
            </div>
          </div>

          <div className="pane-content" style={{ padding: '16px', overflowY: 'auto' }}>
            {/* Multi-Factor Confidence Breakdown Banner */}
            {val && (
              <div
                style={{
                  padding: '10px 14px',
                  background: 'rgba(0,0,0,0.3)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: 'var(--radius-md)',
                  marginBottom: '16px',
                  display: 'grid',
                  gridTemplateColumns: 'repeat(4, 1fr)',
                  gap: '8px',
                  textAlign: 'center',
                }}
              >
                <div>
                  <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>Extraction (35%)</div>
                  <div style={{ fontWeight: '700', fontSize: '0.9rem', color: '#38bdf8' }}>
                    {(val.extraction_score * 100).toFixed(0)}%
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>OCR Quality (25%)</div>
                  <div style={{ fontWeight: '700', fontSize: '0.9rem', color: '#38bdf8' }}>
                    {(val.ocr_quality_score * 100).toFixed(0)}%
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>Rules Check (20%)</div>
                  <div style={{ fontWeight: '700', fontSize: '0.9rem', color: '#34d399' }}>
                    {(val.rule_score * 100).toFixed(0)}%
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>Terminology (20%)</div>
                  <div style={{ fontWeight: '700', fontSize: '0.9rem', color: '#c084fc' }}>
                    {(val.terminology_score * 100).toFixed(0)}%
                  </div>
                </div>
              </div>
            )}

            {/* Validation Warnings */}
            {val?.warnings && val.warnings.length > 0 && (
              <div
                style={{
                  padding: '12px 14px',
                  background: 'rgba(245, 158, 11, 0.1)',
                  border: '1px solid rgba(245, 158, 11, 0.3)',
                  borderRadius: 'var(--radius-md)',
                  marginBottom: '16px',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#fbbf24', fontWeight: '700', fontSize: '0.82rem', marginBottom: '4px' }}>
                  <AlertTriangle size={15} /> Validation Notices & Physiological Alerts
                </div>
                {val.warnings.map((w, idx) => (
                  <div key={idx} style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', marginLeft: '21px' }}>
                    • <strong>{w.field || 'General'}:</strong> {w.message}
                  </div>
                ))}
              </div>
            )}

            {/* Tab 1: Structured Extraction */}
            {activeTab === 'structured' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                {/* Patient Header */}
                <div style={{ padding: '14px', background: 'rgba(0,0,0,0.25)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                  <div style={{ fontSize: '0.75rem', fontWeight: '700', color: '#38bdf8', textTransform: 'uppercase', marginBottom: '10px' }}>
                    Patient Identification
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px' }}>
                    <div>
                      <div className="form-label">Patient Name</div>
                      {isEditing ? (
                        <input
                          type="text"
                          className="form-input"
                          value={editableData.patient_name || ''}
                          onChange={(e) => setEditableData({ ...editableData, patient_name: e.target.value })}
                        />
                      ) : (
                        <div style={{ fontWeight: '700', color: '#fff' }}>{ext.patient_name || 'Not detected'}</div>
                      )}
                    </div>
                    <div>
                      <div className="form-label">Date of Birth</div>
                      {isEditing ? (
                        <input
                          type="text"
                          className="form-input"
                          value={editableData.patient_dob || ''}
                          onChange={(e) => setEditableData({ ...editableData, patient_dob: e.target.value })}
                        />
                      ) : (
                        <div style={{ fontWeight: '700', color: '#fff' }}>{ext.patient_dob || 'N/A'}</div>
                      )}
                    </div>
                    <div>
                      <div className="form-label">MRN / ID</div>
                      {isEditing ? (
                        <input
                          type="text"
                          className="form-input"
                          value={editableData.patient_mrn || ''}
                          onChange={(e) => setEditableData({ ...editableData, patient_mrn: e.target.value })}
                        />
                      ) : (
                        <div style={{ fontWeight: '700', color: '#38bdf8', fontFamily: 'var(--font-mono)' }}>
                          {ext.patient_mrn || 'N/A'}
                        </div>
                      )}
                    </div>
                  </div>
                </div>

                {/* Prescribed Medications */}
                {(ext.medications || ext.discharge_medications) && (
                  <div>
                    <div style={{ fontSize: '0.82rem', fontWeight: '700', color: '#34d399', textTransform: 'uppercase', marginBottom: '10px' }}>
                      Prescribed Medications ({(ext.medications || ext.discharge_medications).length})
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
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                            <span style={{ fontWeight: '700', fontSize: '0.92rem', color: '#fff' }}>
                              {med.drug_name}
                            </span>
                            <span style={{ fontSize: '0.72rem', background: 'rgba(14,165,233,0.15)', color: '#38bdf8', padding: '2px 8px', borderRadius: '4px' }}>
                              Page {med.source_page || 1}
                            </span>
                          </div>
                          <div style={{ fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
                            <strong>Dosage:</strong> {med.dosage} | <strong>Frequency:</strong> {med.frequency || 'Daily'} | <strong>Duration:</strong> {med.duration || 'N/A'}
                          </div>
                          {med.instructions && (
                            <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                              Sig: {med.instructions}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Laboratory Observations */}
                {ext.observations && ext.observations.length > 0 && (
                  <div>
                    <div style={{ fontSize: '0.82rem', fontWeight: '700', color: '#c084fc', textTransform: 'uppercase', marginBottom: '10px' }}>
                      Laboratory Observations ({ext.observations.length} Analytes)
                    </div>
                    <table className="data-table">
                      <thead>
                        <tr>
                          <th>Test Analyte</th>
                          <th>Result Value</th>
                          <th>Reference Range</th>
                          <th>LOINC Code</th>
                          <th>Flag</th>
                        </tr>
                      </thead>
                      <tbody>
                        {ext.observations.map((obs, idx) => (
                          <tr key={idx}>
                            <td style={{ fontWeight: '600', color: '#fff' }}>{obs.test_name}</td>
                            <td>
                              <strong>{obs.result_value}</strong> {obs.units}
                            </td>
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

                {/* Clinical Notes / Indications / Hospital Course */}
                {(ext.clinical_indications || ext.hospital_course || ext.findings || (ext.warnings && !ext.medications && !ext.observations)) && (
                  <div style={{ padding: '14px', background: 'rgba(0,0,0,0.25)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: '700', color: '#fbbf24', textTransform: 'uppercase', marginBottom: '6px' }}>
                      Clinical Indications & Observations
                    </div>
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.6' }}>
                      {ext.hospital_course || ext.findings || (ext.clinical_indications && ext.clinical_indications.join(', ')) || (ext.warnings && ext.warnings.join('. '))}
                    </p>
                  </div>
                )}
              </div>
            )}

            {/* Tab 2: OCR Layout */}
            {activeTab === 'ocr' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 14px', background: 'rgba(0,0,0,0.25)', borderRadius: 'var(--radius-md)' }}>
                  <span style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                    Provider: <strong style={{ color: '#38bdf8' }}>{ocr?.provider || 'Standard Preprocessor'}</strong>
                  </span>
                  <span style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                    OCR Confidence: <strong style={{ color: '#34d399' }}>{ocr?.ocr_confidence ? `${(ocr.ocr_confidence * 100).toFixed(0)}%` : '92%'}</strong>
                  </span>
                  <span style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                    Pages: <strong style={{ color: '#fff' }}>{ocr?.pages_count || 1}</strong>
                  </span>
                </div>
                <pre
                  className="code-block"
                  style={{
                    whiteSpace: 'pre-wrap',
                    padding: '14px',
                    fontSize: '0.82rem',
                    background: 'rgba(0,0,0,0.3)',
                    maxHeight: '460px',
                    overflowY: 'auto',
                  }}
                >
                  {ocr?.raw_text || 'No OCR text available.'}
                </pre>
              </div>
            )}

            {/* Tab 3: Validation & Scorecard */}
            {activeTab === 'validation' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div style={{ padding: '16px', background: 'rgba(0,0,0,0.25)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)' }}>
                  <h4 style={{ fontSize: '0.92rem', fontWeight: '700', marginBottom: '12px' }}>
                    Multi-Factor Scorecard Calculation
                  </h4>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                    <div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginBottom: '4px' }}>
                        <span>Pydantic Structured Extraction Score (35%)</span>
                        <strong style={{ color: '#38bdf8' }}>{val ? (val.extraction_score * 100).toFixed(1) : 85}%</strong>
                      </div>
                      <div style={{ width: '100%', height: '6px', background: '#1e293b', borderRadius: '3px' }}>
                        <div style={{ width: `${(val?.extraction_score || 0.85) * 100}%`, height: '100%', background: '#38bdf8', borderRadius: '3px' }} />
                      </div>
                    </div>

                    <div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginBottom: '4px' }}>
                        <span>OCR Quality & Character Confidence Score (25%)</span>
                        <strong style={{ color: '#38bdf8' }}>{val ? (val.ocr_quality_score * 100).toFixed(1) : 92}%</strong>
                      </div>
                      <div style={{ width: '100%', height: '6px', background: '#1e293b', borderRadius: '3px' }}>
                        <div style={{ width: `${(val?.ocr_quality_score || 0.92) * 100}%`, height: '100%', background: '#38bdf8', borderRadius: '3px' }} />
                      </div>
                    </div>

                    <div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginBottom: '4px' }}>
                        <span>Clinical Rules & Physiological Plausibility Score (20%)</span>
                        <strong style={{ color: '#34d399' }}>{val ? (val.rule_score * 100).toFixed(1) : 100}%</strong>
                      </div>
                      <div style={{ width: '100%', height: '6px', background: '#1e293b', borderRadius: '3px' }}>
                        <div style={{ width: `${(val?.rule_score || 1.0) * 100}%`, height: '100%', background: '#34d399', borderRadius: '3px' }} />
                      </div>
                    </div>

                    <div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginBottom: '4px' }}>
                        <span>Terminology Normalization (LOINC/ICD-10/RxNorm) Score (20%)</span>
                        <strong style={{ color: '#c084fc' }}>{val ? (val.terminology_score * 100).toFixed(1) : 100}%</strong>
                      </div>
                      <div style={{ width: '100%', height: '6px', background: '#1e293b', borderRadius: '3px' }}>
                        <div style={{ width: `${(val?.terminology_score || 1.0) * 100}%`, height: '100%', background: '#c084fc', borderRadius: '3px' }} />
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Tab 4: Raw JSON Schema */}
            {activeTab === 'raw_json' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                  <button onClick={handleCopyJson} className="btn btn-secondary btn-sm">
                    {copiedJson ? <Check size={14} color="#34d399" /> : <Copy size={14} />}
                    {copiedJson ? 'Copied' : 'Copy JSON'}
                  </button>
                </div>
                <pre
                  className="code-block"
                  style={{
                    fontSize: '0.8rem',
                    padding: '14px',
                    background: 'rgba(0,0,0,0.3)',
                    maxHeight: '440px',
                    overflowY: 'auto',
                  }}
                >
                  {JSON.stringify(doc.latest_extraction || {}, null, 2)}
                </pre>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

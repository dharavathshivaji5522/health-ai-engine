import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FileText, Search, UploadCloud, CheckCircle2, ArrowRight, User, Filter, Sparkles } from 'lucide-react';
import { getDocuments, getPatients } from '../services/api';

export default function DocumentListPage() {
  const [docs, setDocs] = useState([]);
  const [patients, setPatients] = useState([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [patientFilter, setPatientFilter] = useState('ALL');
  const [typeFilter, setTypeFilter] = useState('ALL');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [docsData, patientsData] = await Promise.all([getDocuments(), getPatients()]);
      setDocs(docsData);
      setPatients(patientsData);
    } catch (err) {
      console.error('Failed to load documents or patients', err);
    } finally {
      setLoading(false);
    }
  };

  const patientMap = Object.fromEntries(patients.map((p) => [p.id, p]));

  const filtered = docs.filter((d) => {
    const pInfo = patientMap[d.patient_id];
    const patientName = pInfo ? pInfo.full_name : '';
    const patientMrn = pInfo ? pInfo.patient_id : '';

    const matchesSearch =
      d.filename.toLowerCase().includes(search.toLowerCase()) ||
      d.document_type.toLowerCase().includes(search.toLowerCase()) ||
      patientName.toLowerCase().includes(search.toLowerCase()) ||
      patientMrn.toLowerCase().includes(search.toLowerCase());

    const matchesStatus = statusFilter === 'ALL' || d.processing_status === statusFilter;
    const matchesPatient = patientFilter === 'ALL' || String(d.patient_id) === String(patientFilter);
    const matchesType = typeFilter === 'ALL' || d.document_type === typeFilter;

    return matchesSearch && matchesStatus && matchesPatient && matchesType;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="card">
        <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h3 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <FileText size={22} color="#0ea5e9" />
              Document Registry & Ingestion Repository
            </h3>
            <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              All ingested clinical documents with cryptographic SHA-256 hashes, patient foreign keys, and OCR provenance.
            </p>
          </div>
          <Link to="/upload" className="btn btn-primary btn-sm">
            <UploadCloud size={16} /> Upload New Document
          </Link>
        </div>

        {/* Filters */}
        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', marginBottom: '20px' }}>
          <div style={{ flex: 1, minWidth: '240px', position: 'relative' }}>
            <input
              type="text"
              placeholder="Search by filename, patient name, MRN..."
              className="form-input"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              style={{ width: '100%', paddingLeft: '36px' }}
            />
            <Search size={16} style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
          </div>

          <select
            className="form-input"
            style={{ width: 'auto', minWidth: '180px' }}
            value={patientFilter}
            onChange={(e) => setPatientFilter(e.target.value)}
          >
            <option value="ALL">All Patients</option>
            {patients.map((p) => (
              <option key={p.id} value={p.id}>
                {p.full_name} ({p.patient_id})
              </option>
            ))}
          </select>

          <select
            className="form-input"
            style={{ width: 'auto', minWidth: '160px' }}
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
          >
            <option value="ALL">All Document Types</option>
            <option value="PRESCRIPTION">Prescription</option>
            <option value="LABORATORY_REPORT">Laboratory Report</option>
            <option value="DISCHARGE_SUMMARY">Discharge Summary</option>
            <option value="RADIOLOGY_REPORT">Radiology Report</option>
            <option value="PATHOLOGY_REPORT">Pathology Report</option>
          </select>

          <select
            className="form-input"
            style={{ width: 'auto', minWidth: '160px' }}
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="ALL">All Statuses</option>
            <option value="UPLOADED">Uploaded</option>
            <option value="OCR_COMPLETED">OCR Completed</option>
            <option value="EXTRACTED">Extracted</option>
            <option value="REVIEW_REQUIRED">Review Required</option>
            <option value="VERIFIED">Verified</option>
            <option value="STORED">Stored</option>
          </select>
        </div>

        <table className="data-table">
          <thead>
            <tr>
              <th>Document Details</th>
              <th>Type</th>
              <th>Associated Patient</th>
              <th>Size</th>
              <th>Status</th>
              <th>Uploaded At</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((d) => {
              const patient = patientMap[d.patient_id];

              return (
                <tr key={d.id}>
                  <td>
                    <div style={{ fontWeight: '600', color: '#fff' }}>{d.filename}</div>
                    <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
                      SHA-256: {d.sha256_hash ? `${d.sha256_hash.substring(0, 14)}...` : 'N/A'}
                    </div>
                  </td>
                  <td>
                    <span style={{ textTransform: 'capitalize', fontWeight: '500' }}>
                      {d.document_type.replace('_', ' ')}
                    </span>
                  </td>
                  <td>
                    {patient ? (
                      <div>
                        <Link
                          to={`/patients/${patient.id}`}
                          style={{ fontWeight: '700', color: '#38bdf8', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '4px' }}
                        >
                          <User size={13} /> {patient.full_name}
                        </Link>
                        <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
                          {patient.patient_id}
                        </span>
                      </div>
                    ) : (
                      <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Unlinked</span>
                    )}
                  </td>
                  <td>{(d.file_size_bytes / 1024).toFixed(1)} KB</td>
                  <td>
                    <span className={`badge badge-${d.processing_status.toLowerCase()}`}>
                      {d.processing_status}
                    </span>
                  </td>
                  <td style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                    {new Date(d.uploaded_at).toLocaleString()}
                  </td>
                  <td>
                    <Link to={`/documents/${d.id}`} className="btn btn-secondary btn-sm">
                      Inspect <ArrowRight size={14} />
                    </Link>
                  </td>
                </tr>
              );
            })}
            {filtered.length === 0 && !loading && (
              <tr>
                <td colSpan={7} style={{ textAlign: 'center', padding: '30px', color: 'var(--text-muted)' }}>
                  No documents found matching filters.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FileText, Search, UploadCloud, CheckCircle2, ArrowRight } from 'lucide-react';
import { getDocuments } from '../services/api';

export default function DocumentListPage() {
  const [docs, setDocs] = useState([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDocs();
  }, []);

  const loadDocs = async () => {
    try {
      const data = await getDocuments();
      setDocs(data);
    } catch (err) {
      console.error('Failed to load documents', err);
    } finally {
      setLoading(false);
    }
  };

  const filtered = docs.filter((d) => {
    const matchesSearch =
      d.filename.toLowerCase().includes(search.toLowerCase()) ||
      d.document_type.toLowerCase().includes(search.toLowerCase());
    const matchesStatus = statusFilter === 'ALL' || d.processing_status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">
              <FileText size={22} color="#0ea5e9" />
              Document Registry & Processing Repository
            </h3>
            <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              All ingested clinical documents with immutable hashes, OCR extraction, and processing provenance.
            </p>
          </div>
          <Link to="/upload" className="btn btn-primary btn-sm">
            <UploadCloud size={16} /> Upload New
          </Link>
        </div>

        {/* Filters */}
        <div style={{ display: 'flex', gap: '16px', marginBottom: '20px' }}>
          <div style={{ flex: 1, position: 'relative' }}>
            <input
              type="text"
              placeholder="Search documents by filename or category..."
              className="form-input"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <select
            className="form-input"
            style={{ width: '220px' }}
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
              <th>Filename</th>
              <th>Type</th>
              <th>File Size</th>
              <th>Status</th>
              <th>Uploaded At</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((d) => (
              <tr key={d.id}>
                <td>
                  <div style={{ fontWeight: '600', color: '#fff' }}>{d.filename}</div>
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
                    SHA-256: {d.sha256_hash.substring(0, 14)}...
                  </div>
                </td>
                <td>
                  <span style={{ textTransform: 'capitalize' }}>{d.document_type.replace('_', ' ')}</span>
                </td>
                <td>{(d.file_size_bytes / 1024).toFixed(1)} KB</td>
                <td>
                  <span className={`badge badge-${d.processing_status.toLowerCase()}`}>
                    {d.processing_status}
                  </span>
                </td>
                <td>{new Date(d.uploaded_at).toLocaleString()}</td>
                <td>
                  <Link to={`/documents/${d.id}`} className="btn btn-secondary btn-sm">
                    Inspect <ArrowRight size={14} />
                  </Link>
                </td>
              </tr>
            ))}
            {filtered.length === 0 && (
              <tr>
                <td colSpan={6} style={{ textAlign: 'center', padding: '30px', color: 'var(--text-muted)' }}>
                  No documents found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

import React, { useState, useEffect } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import {
  FileText,
  UploadCloud,
  CheckCircle2,
  Users,
  UserPlus,
  Clock,
  LineChart,
  Shield,
  Share2,
  Activity,
  ChevronRight,
  Sparkles,
} from 'lucide-react';
import { getHealth, getReviewQueue } from '../services/api';

export default function AppLayout() {
  const [health, setHealth] = useState(null);
  const [pendingReviews, setPendingReviews] = useState(0);
  const location = useLocation();

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const h = await getHealth();
        setHealth(h);
        const q = await getReviewQueue();
        setPendingReviews(q.total_pending || 0);
      } catch (err) {
        console.error('Status fetch error', err);
      }
    };
    fetchStatus();
    const interval = setInterval(fetchStatus, 8000);
    return () => clearInterval(interval);
  }, []);

  const currentPatientMatch = location.pathname.match(/\/(patients|timeline|lab-trends|insurance|fhir-export)\/([^/]+)/);
  const currentPatientId = currentPatientMatch && currentPatientMatch[2] !== 'new' ? currentPatientMatch[2] : null;

  return (
    <div className="app-container">
      {/* Sidebar Navigation */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-logo-icon">
            <Activity size={22} />
          </div>
          <div className="sidebar-brand">
            <h1>HealthAI Engine</h1>
            <p>Clinical Intelligence Platform</p>
          </div>
        </div>

        <nav className="sidebar-nav">
          <div className="nav-section-title">Core Operations</div>
          <NavLink to="/" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`} end>
            <Activity size={18} />
            <span>Dashboard</span>
          </NavLink>
          <NavLink to="/upload" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <UploadCloud size={18} />
            <span>Document Ingestion</span>
          </NavLink>
          <NavLink to="/documents" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <FileText size={18} />
            <span>Documents Registry</span>
          </NavLink>
          <NavLink to="/review-queue" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <CheckCircle2 size={18} />
            <span>Review Queue</span>
            {pendingReviews > 0 && <span className="nav-badge">{pendingReviews}</span>}
          </NavLink>

          <div className="nav-section-title">Patient Intelligence</div>
          <NavLink to="/patients" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`} end>
            <Users size={18} />
            <span>Patient Registry</span>
          </NavLink>
          <NavLink to="/patients/new" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <UserPlus size={18} />
            <span>+ Add Patient</span>
          </NavLink>
          <NavLink
            to={currentPatientId ? `/timeline/${currentPatientId}` : '/timeline'}
            className={({ isActive }) => `nav-item ${isActive || location.pathname.startsWith('/timeline') ? 'active' : ''}`}
          >
            <Clock size={18} />
            <span>Clinical Timeline</span>
          </NavLink>
          <NavLink
            to={currentPatientId ? `/lab-trends/${currentPatientId}` : '/lab-trends'}
            className={({ isActive }) => `nav-item ${isActive || location.pathname.startsWith('/lab-trends') ? 'active' : ''}`}
          >
            <LineChart size={18} />
            <span>Lab Trends & Analytics</span>
          </NavLink>
          <NavLink
            to={currentPatientId ? `/insurance/${currentPatientId}` : '/insurance'}
            className={({ isActive }) => `nav-item ${isActive || location.pathname.startsWith('/insurance') ? 'active' : ''}`}
          >
            <Shield size={18} />
            <span>Insurance & Claims</span>
          </NavLink>
          <NavLink
            to={currentPatientId ? `/fhir-export/${currentPatientId}` : '/fhir-export'}
            className={({ isActive }) => `nav-item ${isActive || location.pathname.startsWith('/fhir-export') ? 'active' : ''}`}
          >
            <Share2 size={18} />
            <span>FHIR R4 Export</span>
          </NavLink>
        </nav>

        <div className="sidebar-footer">
          <div className="system-status-indicator">
            <span className="status-dot" />
            <span>
              Engine: <strong>{health?.status || 'Online'}</strong> (v1.0)
            </span>
          </div>
        </div>
      </aside>

      {/* Main Workspace */}
      <main className="main-content">
        <header className="top-bar">
          <div className="page-title-area">
            <h2>Multi-Patient Clinical Document Intelligence</h2>
            <p>OCR Extraction · LOINC/SNOMED Normalization · Relational FHIR R4</p>
          </div>
          <div className="top-actions">
            <NavLink to="/patients/new" className="btn btn-secondary btn-sm">
              <UserPlus size={16} />
              + Add Patient
            </NavLink>
            <NavLink to="/upload" className="btn btn-primary btn-sm">
              <UploadCloud size={16} />
              Upload Document
            </NavLink>
          </div>
        </header>

        <div className="page-body">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

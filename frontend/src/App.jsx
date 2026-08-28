import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import AppLayout from './layouts/AppLayout';
import DashboardPage from './pages/DashboardPage';
import DocumentUploadPage from './pages/DocumentUploadPage';
import DocumentListPage from './pages/DocumentListPage';
import DocumentDetailPage from './pages/DocumentDetailPage';
import ReviewQueuePage from './pages/ReviewQueuePage';
import PatientListPage from './pages/PatientListPage';
import AddPatientPage from './pages/AddPatientPage';
import PatientDashboardPage from './pages/PatientDashboardPage';
import PatientTimelinePage from './pages/PatientTimelinePage';
import LabTrendsPage from './pages/LabTrendsPage';
import InsurancePage from './pages/InsurancePage';
import FHIRExportPage from './pages/FHIRExportPage';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<AppLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="upload" element={<DocumentUploadPage />} />
          <Route path="documents" element={<DocumentListPage />} />
          <Route path="documents/:id" element={<DocumentDetailPage />} />
          <Route path="review-queue" element={<ReviewQueuePage />} />
          
          {/* Patient Intelligence Routes */}
          <Route path="patients" element={<PatientListPage />} />
          <Route path="patients/new" element={<AddPatientPage />} />
          <Route path="patients/:id" element={<PatientDashboardPage />} />
          
          <Route path="timeline" element={<PatientTimelinePage />} />
          <Route path="timeline/:id" element={<PatientTimelinePage />} />
          
          <Route path="lab-trends" element={<LabTrendsPage />} />
          <Route path="lab-trends/:id" element={<LabTrendsPage />} />
          
          <Route path="insurance" element={<InsurancePage />} />
          <Route path="insurance/:id" element={<InsurancePage />} />
          
          <Route path="fhir-export" element={<FHIRExportPage />} />
          <Route path="fhir-export/:id" element={<FHIRExportPage />} />
          
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

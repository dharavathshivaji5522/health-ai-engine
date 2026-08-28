import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // Allow up to 60s for full OCR and AI pipeline operations
});

export const getHealth = async () => (await api.get('/health')).data;

// Documents API
export const uploadDocument = async (formData) => {
  const res = await api.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 60000,
  });
  return res.data;
};

export const getDocument = async (docId) => (await api.get(`/documents/${docId}`)).data;
export const getDocuments = async (params = {}) => (await api.get('/documents/', { params })).data;
export const triggerFullProcessing = async (docId) => (await api.post(`/documents/${docId}/process-full`)).data;
export const triggerOCR = async (docId) => (await api.post(`/documents/${docId}/ocr`)).data;
export const triggerClassify = async (docId) => (await api.post(`/documents/${docId}/classify`)).data;
export const triggerExtract = async (docId) => (await api.post(`/documents/${docId}/extract`)).data;
export const triggerValidate = async (docId) => (await api.post(`/documents/${docId}/validate`)).data;

// Patients API
export const getPatients = async (params = {}) => (await api.get('/patients/', { params })).data;
export const getPatient = async (id) => (await api.get(`/patients/${id}`)).data;
export const createPatient = async (payload) => (await api.post('/patients/', payload)).data;
export const updatePatient = async (id, payload) => (await api.put(`/patients/${id}`, payload)).data;
export const getPatientClinicalProfile = async (id) => (await api.get(`/patients/${id}/clinical-profile`)).data;
export const getPatientConditions = async (id) => (await api.get(`/patients/${id}/conditions`)).data;
export const getPatientProcedures = async (id) => (await api.get(`/patients/${id}/procedures`)).data;
export const getPatientMedications = async (id) => (await api.get(`/patients/${id}/medications`)).data;
export const getPatientObservations = async (id) => (await api.get(`/patients/${id}/observations`)).data;
export const getPatientReports = async (id) => (await api.get(`/patients/${id}/reports`)).data;
export const getPatientFHIR = async (id) => (await api.get(`/patients/${id}/fhir`)).data;

// Reports & Trends
export const getPatientTimeline = async (id) => (await api.get(`/reports/patients/${id}/timeline`)).data;
export const getPatientLabTrends = async (id) => (await api.get(`/reports/patients/${id}/lab-trends`)).data;

// Insurance
export const getPatientInsurance = async (id) => (await api.get(`/insurance/patients/${id}`)).data;

// Review Queue
export const getReviewQueue = async () => (await api.get('/review/queue')).data;
export const submitReviewDecision = async (docId, payload) => (await api.post(`/review/${docId}`, payload)).data;

export default api;

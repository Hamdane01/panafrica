// config/api.js - Configuration des URLs de l'API
const API_BASE_URL = 'http://localhost:8000';

export const API_ENDPOINTS = {
  // Écoles
  SCHOOLS: {
    LIST: `${API_BASE_URL}/schools/`,
    ALL: `${API_BASE_URL}/schools/all`,
    CREATE: `${API_BASE_URL}/schools/`,
    DETAIL: (id) => `${API_BASE_URL}/schools/${id}`,
    UPDATE: (id) => `${API_BASE_URL}/schools/${id}`,
    DELETE: (id) => `${API_BASE_URL}/schools/${id}`,
  },
  
  // Étudiants
  STUDENTS: {
    LIST: `${API_BASE_URL}/students/`,
    REGISTER: `${API_BASE_URL}/auth/student-register`,
    DETAIL: (id) => `${API_BASE_URL}/students/${id}`,
    UPDATE: (id) => `${API_BASE_URL}/students/${id}`,
  },
  
  // Pays et villes
  COUNTRIES: {
    LIST: `${API_BASE_URL}/countries/`,
  },
  
  CITIES: {
    LIST: `${API_BASE_URL}/cities/`,
    SEARCH: `${API_BASE_URL}/cities/search`,
  },
  
  // Formations
  DOMAINS: {
    LIST: `${API_BASE_URL}/domains/`,
  },
  
  FILIERES: {
    LIST: `${API_BASE_URL}/filieres/`,
  },
  
  EDUCATION_LEVELS: {
    LIST: `${API_BASE_URL}/education_levels/`,
  },
  
  // Authentification
  AUTH: {
    STUDENT_REGISTER: `${API_BASE_URL}/auth/student-register`,
    SCHOOL_USER_REGISTER: `${API_BASE_URL}/auth/school-user-register`,
  },
  
  // Utilitaires
  ROUTES: `${API_BASE_URL}/routes`,
  DOCS: `${API_BASE_URL}/redoc`,
};

export default API_ENDPOINTS;

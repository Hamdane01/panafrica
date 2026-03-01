// services/apiService.js - Service pour les appels API
import API_ENDPOINTS from '../config/api.js';

class ApiService {
  constructor() {
    this.baseURL = 'http://localhost:8000';
  }

  // Méthode générique pour les requêtes
  async request(endpoint, options = {}) {
    const url = typeof endpoint === 'function' ? endpoint() : endpoint;
    
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    try {
      const response = await fetch(url, config);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      return data;
    } catch (error) {
      console.error('API Error:', error);
      throw error;
    }
  }

  // GET request
  async get(endpoint) {
    return this.request(endpoint, { method: 'GET' });
  }

  // POST request
  async post(endpoint, data) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // PUT request
  async put(endpoint, data) {
    return this.request(endpoint, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // DELETE request
  async delete(endpoint) {
    return this.request(endpoint, { method: 'DELETE' });
  }

  // Services spécifiques
  // Écoles
  async getSchools() {
    return this.get(API_ENDPOINTS.SCHOOLS.LIST);
  }

  async getAllSchools() {
    return this.get(API_ENDPOINTS.SCHOOLS.ALL);
  }

  async createSchool(schoolData) {
    return this.post(API_ENDPOINTS.SCHOOLS.CREATE, schoolData);
  }

  // Étudiants
  async getStudents() {
    return this.get(API_ENDPOINTS.STUDENTS.LIST);
  }

  async registerStudent(studentData) {
    return this.post(API_ENDPOINTS.STUDENTS.REGISTER, studentData);
  }

  // Pays
  async getCountries() {
    return this.get(API_ENDPOINTS.COUNTRIES.LIST);
  }

  // Villes
  async getCities() {
    return this.get(API_ENDPOINTS.CITIES.LIST);
  }

  // Formations
  async getDomains() {
    return this.get(API_ENDPOINTS.DOMAINS.LIST);
  }

  async getFilieres() {
    return this.get(API_ENDPOINTS.FILIERES.LIST);
  }

  async getEducationLevels() {
    return this.get(API_ENDPOINTS.EDUCATION_LEVELS.LIST);
  }
}

export default new ApiService();

import { Injectable } from '@angular/core';
import axios from 'axios';

@Injectable({
  providedIn: 'root'
})
export class ApiService {

  private baseUrl = 'http://localhost:5000';

  constructor() {}

  async trainModel(file: File) {
    const formData = new FormData();
    formData.append('file', file);
    return axios.post(`${this.baseUrl}/train`, formData);
  }

  async predictDiagnosis(age: number, gender: string, body_temp: number, blood_pressure: string,  symptoms: string) {
    return axios.post(`${this.baseUrl}/predict`, { age, gender, body_temp, blood_pressure, symptoms });
  }

  async getModelInfo() {
    return axios.get(`${this.baseUrl}/model-info`);
  }
}

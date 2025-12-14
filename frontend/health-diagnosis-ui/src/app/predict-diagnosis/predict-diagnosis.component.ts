import { Component, OnInit } from '@angular/core';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-predict-diagnosis',
  templateUrl: './predict-diagnosis.component.html',
  styleUrls: ['./predict-diagnosis.component.css']
})
export class PredictDiagnosisComponent implements OnInit {

  age = 0;
  gender = '';
  body_temp = 0.0;
  blood_pressure = '';
  symptoms = '';

  predictions: any;
  isLoading = false;
  error = '';

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
  }

  predict() {
    if (!this.symptoms.trim()) {
      this.error = 'Please enter symptoms';
      return;
    }

    this.isLoading = true;
    this.error = '';
    
    this.apiService.predictDiagnosis(this.age, this.gender, this.body_temp, this.blood_pressure,this.symptoms)
      .then(response => {
        this.predictions = response.data;
        console.log(this.predictions);
      })
      .catch(error => {
        this.error = error.response?.data?.error || 'Prediction failed';
      })
      .finally(() => {
        this.isLoading = false;
      });
  }
}

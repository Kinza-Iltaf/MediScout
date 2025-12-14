import { Component, OnInit } from '@angular/core';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-train-model',
  templateUrl: './train-model.component.html',
  styleUrls: ['./train-model.component.css']
})
export class TrainModelComponent implements OnInit {

   selectedFile: File | null = null;
  trainingStatus = '';
  diagnoses: string[] = [];

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
  }

  onFileSelected(event: any) {
    this.selectedFile = event.target.files[0];
  }

  trainModel() {
    if (this.selectedFile) {
      this.apiService.trainModel(this.selectedFile)
        .then(response => {
          this.trainingStatus = 'Training successful!';
          this.diagnoses = response.data.diagnoses_available;
        })
        .catch(error => {
          this.trainingStatus = `Error: ${error.response?.data?.error || error.message}`;
        });
    }
  }

}

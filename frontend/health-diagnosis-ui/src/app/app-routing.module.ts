import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { TrainModelComponent } from './train-model/train-model.component';
import { PredictDiagnosisComponent } from './predict-diagnosis/predict-diagnosis.component';

const routes: Routes = [
  {
  path: 'train-model',
  component: TrainModelComponent,
},
{
  path: 'chat-bot',
  component: PredictDiagnosisComponent,
},
{
  path: '',
  component: PredictDiagnosisComponent,
},
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule { }

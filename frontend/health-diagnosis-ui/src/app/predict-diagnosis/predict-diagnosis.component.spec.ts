import { ComponentFixture, TestBed } from '@angular/core/testing';

import { PredictDiagnosisComponent } from './predict-diagnosis.component';

describe('PredictDiagnosisComponent', () => {
  let component: PredictDiagnosisComponent;
  let fixture: ComponentFixture<PredictDiagnosisComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ PredictDiagnosisComponent ]
    })
    .compileComponents();

    fixture = TestBed.createComponent(PredictDiagnosisComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});

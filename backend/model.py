import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder, StandardScaler, OneHotEncoder
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.impute import SimpleImputer
from sklearn.multioutput import MultiOutputClassifier
import joblib
import os

MODEL_PATH = "health_model.joblib"
DIAGNOSIS_ENCODER_PATH = "diagnosis_encoder.joblib"
RECOMMENDATION_ENCODER_PATH = "recommendation_encoder.joblib"

def symptom_tokenizer(text):
    return [symptom.strip().lower() for symptom in text.split(',')]

def symptom_preprocessor(text):
    return text if isinstance(text, str) else ""

class SymptomTransformer(BaseEstimator, TransformerMixin):
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            tokenizer=symptom_tokenizer,
            preprocessor=symptom_preprocessor
        )
        self.imputer = SimpleImputer(strategy='constant', fill_value='')
        
    def fit(self, X, y=None):
        X_imputed = self.imputer.fit_transform(X.values.reshape(-1, 1)).ravel()
        self.vectorizer.fit(X_imputed)
        return self
        
    def transform(self, X):
        X_imputed = self.imputer.transform(X.values.reshape(-1, 1)).ravel()
        return self.vectorizer.transform(X_imputed)

class HealthDiagnosisModel:
    def __init__(self):
        self.model = None
        self.diagnosis_encoder = None
        self.recommendation_encoder = None
        self.gender_encoder = OneHotEncoder(handle_unknown='ignore')
        self.is_trained = False
        
    def preprocess_data(self, df):
        """Handle all data preprocessing"""
        # Convert blood pressure
        bp_split = df['Blood_Pressure'].str.split('/', expand=True)
        df['BP_Systolic'] = pd.to_numeric(bp_split[0], errors='coerce').fillna(0)
        df['BP_Diastolic'] = pd.to_numeric(bp_split[1], errors='coerce').fillna(0)
        
        # Handle missing values
        df['Symptoms'] = df['Symptoms'].fillna('')
        df['Body_Temp_C'] = df['Body_Temp_C'].fillna(37.0)
        df['Age'] = df['Age'].fillna(30).astype(int)
        df['Gender'] = df['Gender'].fillna('Unknown')
        
        return df

    def train_model(self, data_path):
        """Train the model with proper data handling"""
        try:
            df = pd.read_csv(data_path)
            df = self.preprocess_data(df)
            
            # Prepare features
            X = df[['Age', 'Gender', 'Body_Temp_C', 'BP_Systolic', 'BP_Diastolic', 'Symptoms']]
            
            # Prepare targets
            y_diagnosis = df['Pre_Diagnosis'].fillna('Unknown')
            y_recommendation = df['Recommendation'].fillna('Consult doctor')
            
            # Fit encoders
            self.diagnosis_encoder = LabelEncoder()
            self.recommendation_encoder = LabelEncoder()
            self.gender_encoder.fit(df[['Gender']])
            
            y = np.column_stack((
                self.diagnosis_encoder.fit_transform(y_diagnosis),
                self.recommendation_encoder.fit_transform(y_recommendation)
            ))
            
            # Build pipeline
            numeric_features = ['Age', 'Body_Temp_C', 'BP_Systolic', 'BP_Diastolic']
            categorical_features = ['Gender']
            text_features = ['Symptoms']
            
            preprocessor = ColumnTransformer([
                ('num', Pipeline([
                    ('imputer', SimpleImputer(strategy='mean')),
                    ('scaler', StandardScaler())
                ]), numeric_features),
                ('cat', Pipeline([
                    ('imputer', SimpleImputer(strategy='constant', fill_value='Unknown')),
                    ('encoder', self.gender_encoder)
                ]), categorical_features),
                ('text', SymptomTransformer(), text_features)
            ])
            
            self.model = Pipeline([
                ('preprocessor', preprocessor),
                ('clf', MultiOutputClassifier(SVC(kernel='linear', probability=True)))
            ])
            
            # Train model
            self.model.fit(X, y)
            self.is_trained = True
            self.save_model()
            return {"status": "Model trained successfully"}
            
        except Exception as e:
            return {"error": str(e)}

    def predict_diagnosis(self, age, gender, body_temp, blood_pressure, symptoms):
        """Make prediction with all health parameters"""
        try:
            # Create input dataframe
            input_df = pd.DataFrame({
                'Age': [int(age) if age not in [None, ""] else 30],
                'Gender': [str(gender) if gender not in [None, ""] else 'Unknown'],
                'Body_Temp_C': [float(body_temp) if body_temp not in [None, ""] else 37.0],
                'Blood_Pressure': [str(blood_pressure) if blood_pressure not in [None, ""] else '0/0'],
                'Symptoms': [str(symptoms) if symptoms not in [None, ""] else '']
            })
            
            # Preprocess (same as training)
            input_df = self.preprocess_data(input_df)
            
            # Predict
            preds = self.model.predict(input_df)
            probas = [estimator.predict_proba(
                self.model['preprocessor'].transform(input_df)
            ) for estimator in self.model['clf'].estimators_]
            
            return {
                "diagnosis": self.diagnosis_encoder.inverse_transform([preds[0][0]])[0],
                "recommendation": self.recommendation_encoder.inverse_transform([preds[0][1]])[0],
                "diagnosis_confidence": float(np.max(probas[0][0])),
                "recommendation_confidence": float(np.max(probas[1][0]))
            }
            
        except Exception as e:
            return {"error": str(e)}

    def save_model(self):
        """Save all model components"""
        joblib.dump({
            'model': self.model,
            'diagnosis_encoder': self.diagnosis_encoder,
            'recommendation_encoder': self.recommendation_encoder,
            'gender_encoder': self.gender_encoder
        }, MODEL_PATH)

    def load_model(self):
        """Load all model components"""
        if os.path.exists(MODEL_PATH):
            data = joblib.load(MODEL_PATH)
            self.model = data['model']
            self.diagnosis_encoder = data['diagnosis_encoder']
            self.recommendation_encoder = data['recommendation_encoder']
            self.gender_encoder = data['gender_encoder']
            self.is_trained = True
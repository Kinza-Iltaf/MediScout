from flask import Flask, request, jsonify
from flask_cors import CORS
from model import HealthDiagnosisModel
import os

app = Flask(__name__)
CORS(app)
diagnosis_model = HealthDiagnosisModel()

@app.route('/train', methods=['POST'])
def train():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    try:
        os.makedirs('data', exist_ok=True)
        filepath = os.path.join('data', 'health_data.csv')
        file.save(filepath)
        
        training_result = diagnosis_model.train_model(filepath)
        if isinstance(training_result, dict) and 'error' in training_result:
            return jsonify(training_result), 500
            
        return jsonify({
            "message": "Model trained successfully",
            "diagnoses_available": (
                list(diagnosis_model.diagnosis_encoder.classes_) 
                if hasattr(diagnosis_model, 'diagnosis_encoder') 
                and diagnosis_model.diagnosis_encoder 
                else []
            )
        }), 200
        
    except Exception as e:
        return jsonify({"error": f"Training failed: {str(e)}"}), 500

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        required_fields = ['age', 'gender', 'body_temp', 'blood_pressure', 'symptoms']
        missing_fields = [field for field in required_fields if field not in data or data[field] is None]
        
        if missing_fields:
            return jsonify({
                "error": "Missing required fields",
                "missing": missing_fields
            }), 400
        
        result = diagnosis_model.predict_diagnosis(
            age=data['age'],
            gender=data['gender'],
            body_temp=data['body_temp'],
            blood_pressure=data['blood_pressure'],
            symptoms=data['symptoms']
        )
        
        if not result or 'error' in result:
            return jsonify(result or {"error": "Prediction failed"}), 503
            
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": f"Prediction error: {str(e)}"}), 500

@app.route('/model-info', methods=['GET'])
def model_info():
    try:
        return jsonify({
            "is_trained": getattr(diagnosis_model, 'is_trained', False),
            "ready": getattr(diagnosis_model, 'is_trained', False),
            "diagnoses": (
                list(diagnosis_model.diagnosis_encoder.classes_)
                if hasattr(diagnosis_model, 'diagnosis_encoder') 
                and diagnosis_model.diagnosis_encoder 
                else []
            )
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
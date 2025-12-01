import os
import numpy as np
import pickle
from flask import Flask, request, render_template, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename
from audio_processing import extract_features_for_file
from tensorflow import keras

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'wav'}
MODEL_DIR = 'model'

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = 'replace-with-a-secure-random-key'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# =======================
# Load model + scaler + encoder
# =======================
with open(os.path.join(MODEL_DIR, 'speaker_cnn_model.pkl'), 'rb') as f:
    model_dict = pickle.load(f)

model = keras.models.model_from_json(model_dict['architecture'])
model.set_weights(model_dict['weights'])

with open(os.path.join(MODEL_DIR, 'scaler.pkl'), 'rb') as f:
    scaler = pickle.load(f)

with open(os.path.join(MODEL_DIR, 'label_encoder.pkl'), 'rb') as f:
    le = pickle.load(f)


# =======================
# Helper: file allowed
# =======================
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# =======================
# Routes
# =======================
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':

        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)

        file = request.files['file']

        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)

            # Extract features
            features = extract_features_for_file(save_path).reshape(1, -1)
            features = scaler.transform(features)

            # Predict
            preds = model.predict(features)
            pred_idx = int(np.argmax(preds, axis=1)[0])
            pred_speaker = le.inverse_transform([pred_idx])[0]

            return render_template('index.html', prediction=pred_speaker, filename=filename)

    return render_template('index.html')


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# =======================
# Run app
# =======================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8501, debug=True)

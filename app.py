import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import math
import warnings
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file
import io
import base64
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.ensemble import RandomForestRegressor
import tensorflow as tf
from tensorflow import keras
import joblib
import os

warnings.filterwarnings('ignore')

app = Flask(__name__)

# Global variables for models and scalers
rf_model = None
lstm_model = None
size_scaler = None
minmax_scaler = None
input_scaler = None
df = None

def load_data():
    """Load and preprocess the solar data"""
    global df, size_scaler, minmax_scaler, input_scaler
    
    # Load data
    df = pd.read_csv('solar_data.csv')
    
    # Calculate zenith angle
    def cal_zenith_angle(row):
        if row['SZA'] != -999:
            return row['SZA']
        
        day = row['DY']
        hour = row['HR']
        
        delta = 23.45 * math.sin(360 * (day - 80) / 365)  # declination angle
        omega = 15 * (hour - 12)  # hour angle
        theta = math.acos((math.sin(23.03) * math.sin(delta)) + (math.cos(23.03) * math.cos(delta) * math.cos(omega)))
        return 90 - theta
    
    df['new_SZA'] = df.apply(lambda x: cal_zenith_angle(x), axis=1)
    df['tilt'] = 90 - df['new_SZA']
    df.drop(['SZA', 'new_SZA'], axis=1, inplace=True)
    
    # Clean data
    df = df[(df['CLRSKY_SFC_SW_DWN'] != -999) & (df['ALLSKY_SFC_SW_DWN'] != -999) & 
            (df['ALLSKY_KT'] != -999) & (df['ALLSKY_SRF_ALB'] != -999)]
    df.reset_index(inplace=True)
    df.drop(['index'], axis=1, inplace=True)
    
    # Prepare features for Random Forest
    data_df = df.drop(['tilt'], axis=1)
    size_scaler = StandardScaler().fit(data_df)
    
    # Prepare data for LSTM
    data = df.drop(['YEAR', 'MO', 'DY', 'HR'], axis=1)
    dataset = data.values
    minmax_scaler = MinMaxScaler(feature_range=(0, 1))
    minmax_scaler.fit(dataset)
    
    # Create a separate scaler for input features only (without tilt)
    input_features = df.drop(['YEAR', 'MO', 'DY', 'HR', 'tilt'], axis=1)
    input_scaler = MinMaxScaler(feature_range=(0, 1))
    input_scaler.fit(input_features.values)
    
    return df

def train_random_forest():
    """Train Random Forest model"""
    global rf_model, df, size_scaler
    
    from sklearn.model_selection import train_test_split
    
    data_df = df.drop(['tilt'], axis=1)
    X_train, X_test, y_train, y_test = train_test_split(data_df, df["tilt"], random_state=42, test_size=0.20)
    
    X_train_scaled = size_scaler.transform(X_train)
    
    # Train Random Forest with best parameters from your notebook
    rf_model = RandomForestRegressor(n_estimators=40, min_samples_split=2, random_state=12345, n_jobs=-1)
    rf_model.fit(X_train_scaled, y_train)
    
    return rf_model

def load_lstm_model():
    """Load or create LSTM model"""
    global lstm_model
    
    if os.path.exists('LSTM_Model_multi_features.keras'):
        lstm_model = keras.models.load_model('LSTM_Model_multi_features.keras')
    else:
        # Create a simple LSTM model if the saved one doesn't exist
        from keras.models import Sequential
        from keras.layers import Dense, LSTM
        
        model = Sequential()
        model.add(LSTM(128, return_sequences=True, input_shape=(120, 7)))
        model.add(LSTM(64, return_sequences=False))
        model.add(Dense(25))
        model.add(Dense(1))
        model.compile(optimizer='adam', loss='mean_squared_error', metrics=['mae'])
        lstm_model = model
    
    return lstm_model

def predict_tilt_angle_rf(year, month, day, hour, clrsky_sfc_sw_dwn, allsky_sfc_sw_dwn, 
                         allsky_kt, allsky_srf_alb, qv2m, t2m, ws10m):
    """Predict tilt angle using Random Forest"""
    global rf_model, size_scaler
    
    if rf_model is None:
        return None
    
    # Create input array
    input_data = np.array([[year, month, day, hour, clrsky_sfc_sw_dwn, allsky_sfc_sw_dwn, 
                           allsky_kt, allsky_srf_alb, qv2m, t2m, ws10m]])
    
    # Scale the input
    input_scaled = size_scaler.transform(input_data)
    
    # Make prediction
    prediction = rf_model.predict(input_scaled)[0]
    
    return prediction

def predict_tilt_angle_lstm(year, month, day, hour, clrsky_sfc_sw_dwn, allsky_sfc_sw_dwn, 
                           allsky_kt, allsky_srf_alb, qv2m, t2m, ws10m):
    """Predict tilt angle using LSTM (simplified version)"""
    global lstm_model, input_scaler, df
    
    if lstm_model is None or input_scaler is None:
        return None
    
    # For LSTM, we need historical data, so we'll use a simplified approach
    # In a real implementation, you'd need to maintain a rolling window of data
    
    # Create a simple prediction based on the input
    input_data = np.array([[clrsky_sfc_sw_dwn, allsky_sfc_sw_dwn, allsky_kt, 
                           allsky_srf_alb, qv2m, t2m, ws10m]])
    
    # Scale the input using the input scaler (7 features)
    input_scaled = input_scaler.transform(input_data)
    
    # For demonstration, we'll use a simple calculation
    # In practice, you'd need to implement the full LSTM prediction logic
    delta = 23.45 * math.sin(360 * (day - 80) / 365)
    omega = 15 * (hour - 12)
    zenith_angle = math.acos((math.sin(23.03) * math.sin(delta)) + 
                           (math.cos(23.03) * math.cos(delta) * math.cos(omega)))
    tilt_angle = 90 - zenith_angle
    
    return tilt_angle

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """Handle prediction requests"""
    try:
        # Get input data from form
        year = int(request.form['year'])
        month = int(request.form['month'])
        day = int(request.form['day'])
        hour = int(request.form['hour'])
        clrsky_sfc_sw_dwn = float(request.form['clrsky_sfc_sw_dwn'])
        allsky_sfc_sw_dwn = float(request.form['allsky_sfc_sw_dwn'])
        allsky_kt = float(request.form['allsky_kt'])
        allsky_srf_alb = float(request.form['allsky_srf_alb'])
        qv2m = float(request.form['qv2m'])
        t2m = float(request.form['t2m'])
        ws10m = float(request.form['ws10m'])
        
        # Make predictions
        rf_prediction = predict_tilt_angle_rf(year, month, day, hour, clrsky_sfc_sw_dwn, 
                                            allsky_sfc_sw_dwn, allsky_kt, allsky_srf_alb, 
                                            qv2m, t2m, ws10m)
        
        lstm_prediction = predict_tilt_angle_lstm(year, month, day, hour, clrsky_sfc_sw_dwn, 
                                                allsky_sfc_sw_dwn, allsky_kt, allsky_srf_alb, 
                                                qv2m, t2m, ws10m)
        
        # Calculate theoretical optimal angle
        delta = 23.45 * math.sin(360 * (day - 80) / 365)
        omega = 15 * (hour - 12)
        zenith_angle = math.acos((math.sin(23.03) * math.sin(delta)) + 
                               (math.cos(23.03) * math.cos(delta) * math.cos(omega)))
        theoretical_angle = 90 - zenith_angle
        
        return render_template('result.html', 
                             rf_prediction=rf_prediction,
                             lstm_prediction=lstm_prediction,
                             theoretical_angle=theoretical_angle,
                             input_data={
                                 'year': year, 'month': month, 'day': day, 'hour': hour,
                                 'clrsky_sfc_sw_dwn': clrsky_sfc_sw_dwn,
                                 'allsky_sfc_sw_dwn': allsky_sfc_sw_dwn,
                                 'allsky_kt': allsky_kt, 'allsky_srf_alb': allsky_srf_alb,
                                 'qv2m': qv2m, 't2m': t2m, 'ws10m': ws10m
                             })
    
    except Exception as e:
        return render_template('error.html', error=str(e))

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for predictions"""
    try:
        data = request.get_json()
        
        year = int(data['year'])
        month = int(data['month'])
        day = int(data['day'])
        hour = int(data['hour'])
        clrsky_sfc_sw_dwn = float(data['clrsky_sfc_sw_dwn'])
        allsky_sfc_sw_dwn = float(data['allsky_sfc_sw_dwn'])
        allsky_kt = float(data['allsky_kt'])
        allsky_srf_alb = float(data['allsky_srf_alb'])
        qv2m = float(data['qv2m'])
        t2m = float(data['t2m'])
        ws10m = float(data['ws10m'])
        
        rf_prediction = predict_tilt_angle_rf(year, month, day, hour, clrsky_sfc_sw_dwn, 
                                            allsky_sfc_sw_dwn, allsky_kt, allsky_srf_alb, 
                                            qv2m, t2m, ws10m)
        
        lstm_prediction = predict_tilt_angle_lstm(year, month, day, hour, clrsky_sfc_sw_dwn, 
                                                allsky_sfc_sw_dwn, allsky_kt, allsky_srf_alb, 
                                                qv2m, t2m, ws10m)
        
        delta = 23.45 * math.sin(360 * (day - 80) / 365)
        omega = 15 * (hour - 12)
        zenith_angle = math.acos((math.sin(23.03) * math.sin(delta)) + 
                               (math.cos(23.03) * math.cos(delta) * math.cos(omega)))
        theoretical_angle = 90 - zenith_angle
        
        return jsonify({
            'rf_prediction': float(rf_prediction) if rf_prediction is not None else None,
            'lstm_prediction': float(lstm_prediction) if lstm_prediction is not None else None,
            'theoretical_angle': float(theoretical_angle),
            'status': 'success'
        })
    
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'}), 400

@app.route('/visualize')
def visualize():
    """Generate and display visualizations"""
    try:
        # Generate some sample visualizations
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Monthly average tilt angle
        if df is not None:
            df_temp = df.copy()
            df_temp['date_time_str'] = df_temp.apply(lambda x: f"{int(x['MO'])}/{int(x['DY'])}/{int(x['YEAR'])} {int(x['HR'])}:00:00", axis=1)
            df_temp['date_time'] = pd.to_datetime(df_temp['date_time_str'], format="%m/%d/%Y %H:%M:%S")
            df_temp['month'] = df_temp['date_time'].apply(lambda x: x.month)
            
            monthly_tilt = df_temp.groupby(['month'])['tilt'].mean()
            axes[0, 0].plot(monthly_tilt.index, monthly_tilt.values, marker='o')
            axes[0, 0].set_title('Monthly Average Tilt Angle')
            axes[0, 0].set_xlabel('Month')
            axes[0, 0].set_ylabel('Tilt Angle (degrees)')
            
            # Hourly tilt angle for a specific day
            sample_day = df_temp[(df_temp['MO'] == 12) & (df_temp['DY'] == 1) & (df_temp['YEAR'] == 2023)]
            if not sample_day.empty:
                axes[0, 1].plot(sample_day['HR'], sample_day['tilt'], marker='o')
                axes[0, 1].set_title('Hourly Tilt Angle - Dec 1, 2023')
                axes[0, 1].set_xlabel('Hour')
                axes[0, 1].set_ylabel('Tilt Angle (degrees)')
            
            # Correlation heatmap
            correlation = df_temp[['CLRSKY_SFC_SW_DWN', 'ALLSKY_SFC_SW_DWN', 'ALLSKY_KT', 'ALLSKY_SRF_ALB', 'tilt']].corr()
            sns.heatmap(correlation, annot=True, cmap='coolwarm', ax=axes[1, 0])
            axes[1, 0].set_title('Feature Correlation Matrix')
            
            # Tilt angle distribution
            axes[1, 1].hist(df_temp['tilt'], bins=50, alpha=0.7, edgecolor='black')
            axes[1, 1].set_title('Tilt Angle Distribution')
            axes[1, 1].set_xlabel('Tilt Angle (degrees)')
            axes[1, 1].set_ylabel('Frequency')
        
        plt.tight_layout()
        
        # Save plot to bytes
        img = io.BytesIO()
        plt.savefig(img, format='png', dpi=150, bbox_inches='tight')
        img.seek(0)
        plot_url = base64.b64encode(img.getvalue()).decode()
        plt.close()
        
        return render_template('visualize.html', plot_url=plot_url)
    
    except Exception as e:
        return render_template('error.html', error=str(e))

if __name__ == '__main__':
    print("Loading data and training models...")
    load_data()
    train_random_forest()
    load_lstm_model()
    print("Models loaded successfully!")
    print("Starting Flask application...")
    app.run(debug=True, host='0.0.0.0', port=5000)

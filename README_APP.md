# Solar Panel Tilt Angle Prediction Web Application

A comprehensive web application for predicting optimal solar panel tilt angles using machine learning models including Random Forest and LSTM neural networks.

## Features

- **Interactive Web Interface**: User-friendly form for inputting solar and weather data
- **Multiple ML Models**: Random Forest and LSTM predictions with theoretical calculations
- **Data Visualizations**: Charts showing monthly patterns, hourly trends, and correlations
- **Real-time Predictions**: Instant tilt angle recommendations
- **Responsive Design**: Works on desktop and mobile devices
- **API Endpoints**: RESTful API for programmatic access

## Installation

1. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Ensure Data File is Present**:
   - Make sure `solar_data.csv` is in the project root directory

3. **Run the Application**:
   ```bash
   python app.py
   ```

4. **Access the Application**:
   - Open your web browser and go to `http://localhost:5000`

## Usage

### Web Interface

1. **Navigate to the Home Page**: Enter solar and weather parameters
2. **Fill in Required Fields**:
   - Date and time (year, month, day, hour)
   - Solar radiation data (clear sky and all sky)
   - Weather conditions (temperature, humidity, wind speed)
3. **Click "Predict Tilt Angle"** to get recommendations
4. **View Results**: Compare Random Forest, LSTM, and theoretical predictions
5. **Explore Visualizations**: Click "View Visualizations" for data insights

### API Usage

Send POST requests to `/api/predict` with JSON data:

```json
{
    "year": 2023,
    "month": 12,
    "day": 1,
    "hour": 12,
    "clrsky_sfc_sw_dwn": 500.0,
    "allsky_sfc_sw_dwn": 450.0,
    "allsky_kt": 0.6,
    "allsky_srf_alb": 0.2,
    "qv2m": 8.5,
    "t2m": 25.0,
    "ws10m": 2.5
}
```

## Project Structure

```
EDUNET/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── solar_data.csv        # Training data
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── result.html
│   ├── visualize.html
│   └── error.html
├── static/              # CSS and JavaScript
│   ├── style.css
│   └── script.js
└── README_APP.md        # This file
```

## Models Used

1. **Random Forest Regressor**: Trained with optimal hyperparameters (n_estimators=40, min_samples_split=2)
2. **LSTM Neural Network**: Deep learning model for time-series prediction
3. **Theoretical Calculation**: Mathematical model based on astronomical calculations

## Features

- **Form Validation**: Real-time validation with helpful error messages
- **Sample Data**: One-click sample data filling for testing
- **Responsive Design**: Bootstrap-based responsive interface
- **Data Persistence**: Form data auto-saves to localStorage
- **Keyboard Shortcuts**: Ctrl+Enter to submit, Escape to clear
- **Loading States**: Visual feedback during processing
- **Error Handling**: Graceful error handling with user-friendly messages

## Technical Details

- **Backend**: Flask web framework
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **ML Libraries**: scikit-learn, TensorFlow, XGBoost
- **Data Processing**: pandas, numpy
- **Visualization**: matplotlib, seaborn

## Troubleshooting

1. **Port Already in Use**: Change the port in `app.py` (line 200)
2. **Missing Dependencies**: Run `pip install -r requirements.txt`
3. **Data File Missing**: Ensure `solar_data.csv` is in the project root
4. **Model Loading Issues**: The app will create simple models if saved models aren't found

## Development

To modify or extend the application:

1. **Add New Models**: Update the model training functions in `app.py`
2. **Modify UI**: Edit templates in the `templates/` directory
3. **Styling**: Update `static/style.css`
4. **Functionality**: Modify `static/script.js`

## License

This project is part of the EDUNET solar panel optimization system.

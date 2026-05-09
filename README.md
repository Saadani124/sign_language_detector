# Sign Language Subtitles

A real-time sign language recognition system built with Python, MediaPipe, OpenCV, and TensorFlow/Keras. This project uses computer vision to track hand landmarks and translates gestures into text in real-time, functioning as an automated subtitle generator for sign language. It also includes text-to-speech integration to speak the translated gestures aloud.

## Features

- **Real-Time Hand Tracking**: Uses Google's MediaPipe for robust and fast 3D hand landmark detection.
- **Custom Gesture Training**: Easily collect your own data and train a custom neural network to recognize new gestures.
- **Robust Prediction Smoothing**: Employs a sliding window history mechanism to prevent flickering and ensure stable gesture recognition.
- **Text-to-Speech (TTS)**: Automatically speaks the recognized words/sentences aloud using the Windows SAPI voice engine.
- **Real-Time UI**: Displays the recognized sentence, prediction confidence bars, and system FPS directly on the camera feed.

## Project Structure

```
├── data/
│   └── raw/                # Where collected CSV data for gestures is stored
├── models/                 # Saved Keras models (.h5) and label encoders/scalers
├── src/
│   ├── camera_test.py      # Quick script to verify webcam functionality
│   ├── collect_data.py     # Script to record new gestures and save landmark data
│   ├── hand_detection.py   # Basic MediaPipe hand detection visualizer
│   ├── realtime_predict.py # Main script: predicts gestures and displays subtitles/TTS
│   └── train_model.py      # Trains a Keras neural network on the collected data
├── requirements.txt        # Python dependencies
└── README.md
```

## Setup & Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/sign_language_subtitles.git
   cd sign_language_subtitles
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### 1. Collect Data
To train the model on new gestures, run the data collection script. It will prompt you for a gesture name and collect samples.
```bash
python src/collect_data.py
```
*Note: Make sure to edit the `gesture` variable inside the script to name your specific sign.*

### 2. Train the Model
Once you have collected data for all your gestures, train the neural network:
```bash
python src/train_model.py
```
This will read the CSV files from `data/raw/`, normalize the features, train a deep learning model, and save the weights and scaler to the `models/` directory.

### 3. Run Real-Time Subtitles
Start the real-time prediction and text-to-speech engine:
```bash
python src/realtime_predict.py
```
- Perform the trained gestures in front of the camera.
- The recognized gestures will form a sentence on the screen.
- The system will speak the recognized words aloud.
- Press **'c'** to clear the current sentence.
- Press **'q'** to quit.

## Requirements
- Python 3.9+
- Windows (for `pywin32` Text-to-Speech SAPI integration)
- Webcam

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

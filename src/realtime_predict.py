import threading
import cv2
import time
import mediapipe as mp
import numpy as np
from keras.models import load_model
from collections import deque
import win32com.client
import joblib



#load model and labels
model = load_model("models/gesture_model.h5", compile=False)
labels = np.load("models/labels.npy", allow_pickle=True)

# load scaler (same one used in training)
scaler = joblib.load("models/scaler.pkl")

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_drawing = mp.solutions.drawing_utils
cap = cv2.VideoCapture(0)
current_text=""

history=deque(maxlen=6)
sentence=""
last_added=""
last_time=time.time()

# Initialize text-to-speech engine
speaker = win32com.client.Dispatch("SAPI.SpVoice")

#UI setup
prev_time = time.time() #FPS calculation
cv2.namedWindow("Gesture Recognition", cv2.WINDOW_NORMAL)



while True:
    ret,frame = cap.read()
    if not ret:
        break

    rgb=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result=hands.process(rgb)

    if result.multi_hand_landmarks:

        all_predictions = []
        for hand_landmarks in result.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            landmarks = hand_landmarks.landmark
            # Use wrist as origin
            base_x = landmarks[0].x
            base_y = landmarks[0].y
            base_z = landmarks[0].z

            landmark_list = []
            for lm in hand_landmarks.landmark:
                landmark_list.extend([
                    lm.x - base_x,
                    lm.y - base_y,
                    lm.z - base_z
                ])

            input_normal = np.array(landmark_list).reshape(1, -1)

            # normalize using training scaler
            input_normal = scaler.transform(input_normal)

            pred_normal = model.predict(input_normal, verbose=0)
            all_predictions.append(pred_normal)

        # Combine all predictions (both hands)
        combined_pred = np.mean(all_predictions, axis=0)

        class_id = np.argmax(combined_pred)
        gesture = labels[class_id]
        confidence = combined_pred[0][class_id]


        if confidence > 0.6:
            history.append(gesture)

        if len(history) == history.maxlen:
            current_text=max(set(history),key=history.count)
        else:
            current_text=""

        #add word only if it's different and stable
        if current_text != "" and current_text != last_added and time.time() - last_time > 0.9:

            sentence+=current_text+" "
            last_added=current_text
            last_time=time.time()
            print("Added:", current_text)

            # Speak the new sentence
            speaker.Speak(current_text, 1)
            
    else:
        #no hand detected =reset memory
        history.clear()
        last_added = ""
        current_text = ""
        confidence = 0

    #display the predicted gesture (maghir ma nefhmo)
    
    h, w, _ = frame.shape
    # --- Grey background box ---
    cv2.rectangle(frame, (0, 0), (w, 80), (0, 0, 0), -1)  # grey bar
    
    #FPS calculation
    current_time = time.time()
    fps = 1 / max((current_time - prev_time), 1e-5)
    prev_time = current_time
    cv2.putText(frame,
                f"FPS: {int(fps)}",
                (10, h - 10),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0, 0, 255),2)

    # Gesture text
    cv2.putText(frame, 
                f'Gesture: {sentence}',
                (10,30), cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (255,255,255), 2)

    # Confidence text
    conf_percent = int(confidence * 100) if 'confidence' in locals() else 0
    cv2.putText(frame,
                f'Confidence: {conf_percent}%',
                (10,60), cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0,255,0) if conf_percent > 70 else (0,165,255), 2)

    # Confidence bar
    bar_x = 200
    bar_y = 45
    bar_width = 200
    bar_height = 15

    filled_width = int((conf_percent / 100) * bar_width)

    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (255,255,255), 1)
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + filled_width, bar_y + bar_height), (0,255,0), -1)

    cv2.imshow("Gesture Recognition", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    if key == ord('c'):
        sentence=""
        last_added=""
        history.clear()
        current_text=""

cap.release()
cv2.destroyAllWindows()

import cv2
import mediapipe as mp
import csv
import os
import time
import numpy as np
import winsound # for beep sound


#config
gesture="test"  
samples=400
path='data/raw'

os.makedirs(path,exist_ok=True)
file_path=os.path.join(path, f"{gesture}.csv")

mp_hands=mp.solutions.hands
hands=mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap=cv2.VideoCapture(0)

data=[]
count=0

print(f"📸 Collecting data for gesture: {gesture}")
print("press q to stop")

#countdown before starting
start_time = time.time()
recording = False

last_saved_time = 0  #for 0.15s spacing

prev_landmarks = None  #for hold still detection

while cap.isOpened() and count<samples:

    ret,frame=cap.read()
    if not ret:
        break
    
    rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
    result=hands.process(rgb)

    #3 seconds countdown before recording
    if not recording:
        remaining = 3 - int(time.time() - start_time)

        # black background for countdown
        cv2.rectangle(frame, (0, 0), (400, 80), (0, 0, 0), -1)
        cv2.putText(frame, f"Get ready... {remaining}",
                    (10, 50), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 255), 2)

        if remaining <= 0:
            recording = True

        cv2.imshow("collecting data",frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
        continue
    

    warning_text = "" #to show warnings
    stable = False #hold still flag

    if result.multi_hand_landmarks:
        hand_landmarks=result.multi_hand_landmarks[0]

        landmarks = hand_landmarks.landmark

        #distance check (hand too close/too far)
        #use distance between wrist and middle fingertip as scale reference
        
        wrist = landmarks[0]
        middle_tip = landmarks[12]

        hand_size = np.sqrt(
            (wrist.x - middle_tip.x)**2 +
            (wrist.y - middle_tip.y)**2
        )
        if hand_size < 0.35:
            warning_text = "Hand too far"
            

        elif hand_size > 0.75:
            warning_text = "Hand too close"
            

        

        #hold still detection
        current_landmarks = np.array([[lm.x, lm.y, lm.z] for lm in landmarks])

        if prev_landmarks is not None:
            movement = np.mean(
                np.linalg.norm(current_landmarks - prev_landmarks, axis=1))
            if movement < 0.016:  # small movement threshold
                stable = True
            else:
                stable = False
        prev_landmarks = current_landmarks

        
        base_x = landmarks[0].x
        base_y = landmarks[0].y
        base_z = landmarks[0].z
        
        row=[]
        for lm in hand_landmarks.landmark:
            row.extend([
                lm.x - base_x,
                lm.y - base_y,
                lm.z - base_z
            ])

        #save sample every 0.15 seconds (avoid duplicates) if:
        # -hand is at good distance
        # -hand is stable
        if warning_text == "" and stable and time.time()-last_saved_time>0.15:

            #save normal sample
            normal_row = row.copy()
            normal_row.append(gesture)
            data.append(normal_row)

            #save mirrored sample (flip X)
            mirrored_row = []
            for i in range(0, len(row), 3):
                mirrored_row.extend([
                    -row[i],      # flip X
                     row[i+1],    # keep Y
                     row[i+2]     # keep Z
                ])
            mirrored_row.append(gesture)
            data.append(mirrored_row)

            count+=1
            last_saved_time = time.time()
            
        #black background for counter
        text = f"Samples: {count}/{samples}"
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)
        cv2.rectangle(frame, (10, 40 - th - 10), (10 + tw + 10, 40), (0, 0, 0), -1)
        cv2.putText(frame, text,
                    (15, 40 - 5), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 0), 2)
        
        # show warning
        if warning_text != "":
            cv2.putText(frame, warning_text,
                        (10, 100), cv2.FONT_HERSHEY_SIMPLEX,
                        1, (0, 0, 255), 2)

        # show stability state
        if not stable:
            status_text="Hold still"
            winsound.Beep(1000, 50)
        else:
            status_text="Good"
        color = (0, 0, 255) if not stable else (0, 255, 0)
        cv2.putText(frame, status_text,
                    (10, 140), cv2.FONT_HERSHEY_SIMPLEX,
                    1, color, 2)
        
    cv2.imshow("collecting data",frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

with open(file_path,mode='w',newline="") as f:
    file=csv.writer(f)
    file.writerows(data)

print(f"saved {count} samples to {file_path}")

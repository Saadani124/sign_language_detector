import cv2
import mediapipe as mp



mp_hands = mp.solutions.hands
hands= mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw=mp.solutions.drawing_utils

cap=cv2.VideoCapture(0)

while True:
    ret,frame=cap.read()
    if not ret:
        break
    
    #convert BGR (openCV) to RGB (mediapipe)
    rgb_frame=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)

    #process frame
    result=hands.process(rgb_frame)

    #if hand detected
    if result.multi_hand_landmarks:

        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            #extract coordinates
            landmark=[]
            for lm in hand_landmarks.landmark:
                landmark.extend([lm.x,lm.y,lm.z])

    cv2.imshow('Hand detection', frame)


    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
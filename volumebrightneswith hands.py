import cv2
import numpy as np
import mediapipe as mp
from pycaw.pycaw import AudioUtilities,IAudioEndpointVolume
from comtypes import CLSCTX_ALL
from math import hypot
mp_hands=mp.solutions.hands
hands=mp_hands.Hands(min_detection_confidence=0.7,min_tracking_confidence=0.7)
mp_draw=mp.solutions.drawing_utils
try:
    devices=AudioUtilities.GetSpeakers()
    interface=devices.Activate(IAudioEndpointVolume._iid_,CLSCTX_ALL,None)
    volume=interface.QueryInterface(IAudioEndpointVolume)
    volume_range=volume.GetVolumeRange()
    min_vol=volume_range[0]
    max_vol=volume_range[1]
except Exception as e:
    print("Error initialised at",e)
    exit()
cam=cv2.VideoCapture(0)
if not cam.isOpened():
    print("Couldn't capture")
    exit()
while True:
    success,image=cam.read()
    if not success:
        print("Failed to read the image")
        break
    image=cv2.flip(image,1)
    imageRGB=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
    result=hands.process(imageRGB)
    if result.multi_hand_landmarks and result.multi_handedness:
        for i,hand_landmarks in enumerate(result.multi_hand_landmarks):
            hand_label=result.multi_handedness[i].classification[0].label
            mp_draw.draw_landmarks(image,hand_landmarks,mp_hands.HAND_CONNECTIONS)
            thumb_tip=hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            index_tip=hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            h,w,_=image.shape
            thumbpose=(int(thumb_tip.x*w),int(thumb_tip.y*h))
            indexpose=(int(index_tip.x*w),int(index_tip.y*h))
            cv2.circle(image,thumbpose,10,(123,0,123),cv2.FILLED)
            cv2.circle(image,indexpose,10,(45,10,0),cv2.FILLED)
            cv2.line(image,thumbpose,indexpose,(0,255,0),2)
            distance=hypot(indexpose[0]-thumbpose[0],indexpose[1]-thumbpose[1])
            if hand_label=="Right":
                vol=np.interp(distance,[30,300],[min_vol,max_vol])
                try:
                    volume.SetMasterVolumeLevel(vol,None)
                except:
                    print("Error")
    cv2.imshow("Control,image")
    if cv2.waitKey(1)& 0xFF==ord("q"):
        break
cam.release()
cv2.destroyAllWindows()


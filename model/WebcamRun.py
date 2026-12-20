import cv2
from ultralytics import YOLO
import pygame
from datetime import datetime
from helperFunctions.lights import TurnOnLights
import time
import platform


WEIGHTS = "runs/detect/lying_in_bed/weights/best.pt"
SOUND_PATHS = {
    "boom": "media/boom.mp3",
    "wakeup": "media/wakeup.mp3",
    "pipe": "media/pipesound.mp3",
    "yay": "media/yay.mp3"
}
if platform.system() == "Windows":
    CAM = 1
else:
    CAM = "/dev/v4l/by-id/usb-046d_Brio_100_2625APEBEZJ8-video-index0"
#Essnecally a DEBUG var for testing vs showing the persons current bed position.
SCREEN = True

#model conf, inital set to 0.5 for regression testing
Confidence = .7

#opens webcam and applys YOLO model to all frames
def main(end_time):
    model = YOLO(WEIGHTS)
    pygame.mixer.init()
    boom_sound = pygame.mixer.Sound(SOUND_PATHS.get("boom"))
    wakeup_sound = pygame.mixer.Sound(SOUND_PATHS.get("wakeup"))
    half_length_ms = int((wakeup_sound.get_length()*1000)/2)
    pipe_sound = pygame.mixer.Sound(SOUND_PATHS.get("pipe"))
    yay_sound = pygame.mixer.Sound(SOUND_PATHS.get("yay"))


    #open the cam using windows DSHOW driver

    if platform.system() == "Windows":
        camera = cv2.VideoCapture(CAM, cv2.CAP_DSHOW)
    else:
        camera = cv2.VideoCapture(CAM, cv2.CAP_V4L2)
    #cam failsafe
    if not camera.isOpened():
        raise MemoryError("Camera not opened")
        return

    #main model application loop
    #Frab frame by frame, then apply YOLO to seek a label
    times_sleepy = 0
    Times_up = 0
    PlayHorray = True
    cont = True
    while cont:
        if datetime.now() >= end_time:
            break
        OK, frame = camera.read()

        if not OK:
            print("shits wack")
            break
        #YOLO application and frame result grab
        results = model(frame, conf=Confidence, verbose=False)
        result = results[0]

        #Display boxes based off of the model frame responce
        boxes = result.boxes
        names = result.names
        annotation = result.plot()

        detection_count = 0
        #print model results
        for box in boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            class_name = names[class_id]    
            detection_count = detection_count + 1
            print(f"Detected: {class_name}\nCI: {(round(confidence, 2)*100)}%")

        #display on screen
        if detection_count > 0:
            status_text = "Laying"
        else:
            status_text = "n/a"
            Times_up += 1
        if status_text == "Laying":
            times_sleepy += 1
            Times_up = 0
            if not pygame.mixer.get_busy():
                times_sleepy += 1
                boom_sound.play()
                if times_sleepy >3:
                    wakeup_sound.play(maxtime=half_length_ms)
                    if times_sleepy % 2 == 0:
                        boom_sound.play()
                if times_sleepy > 5:
                    pipe_sound.play()
                    times_sleepy = 0
            
        if status_text == "n/a" and Times_up > 200 and PlayHorray:
            yay_sound.play()
            PlayHorray =False
            
        cv2.putText(annotation, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)

        #show window
        if SCREEN:
            cv2.imshow("UpOrElse", annotation)

            #cancelation
            key_pressed = cv2.waitKey(1) & 0xFF
            if key_pressed == ord("q"):
                break
    camera.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
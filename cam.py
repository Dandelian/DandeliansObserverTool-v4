import cv2
import os
import time
from pygrabber.dshow_graph import FilterGraph
import configreader_new as configreader


configPath = os.path.expanduser("~\\Documents\\DandeliansController\\") 
configName = "cam"
config = {
        'videoSource':0,
        'pictureWidth':1920,
        'pictureHeight':1080,
    }

class CamHandler():
    camInitiated = False


    def initCam(self):
        #print camera devices
        self.devices = FilterGraph().get_input_devices()
        print("------------------------------")
        print("Available Cameras:")
        for i in range(self.devices.__len__()):
            if i == config['videoSource']: print("\033[1m" + (str)(i) + " - " + self.devices[i] + "\033[0m")
            else: print(i, "-", self.devices[i])
        #print("Cam is set to:", self.devices[config['videoSource']])

        self.cam = cv2.VideoCapture(config['videoSource'])
        self.cam.set(cv2.CAP_PROP_FRAME_WIDTH, config['pictureWidth'])
        self.cam.set(cv2.CAP_PROP_FRAME_HEIGHT, config['pictureHeight'])

        print("Frame resolution set to: " + str(self.cam.get(cv2.CAP_PROP_FRAME_WIDTH)) + ", " + str(self.cam.get(cv2.CAP_PROP_FRAME_HEIGHT)))
        self.camInitiated = True
        print("------------------------------")

        return self.cam
    
    def getFrame(self):
        _, img = self.cam.read()
        return img

    def __init__(self):
        global config
        config = configreader.initializeConfig(configName, config)
        self.initCam()

if __name__ == '__main__':
    camHandler = CamHandler()
    print("Starting Loop")
    while True: 
        _, img = camHandler.cam.read()
        cv2.imshow('Hi', img)
        key = cv2.waitKey(20)
        if key == 27:
            break

    time.sleep(5)

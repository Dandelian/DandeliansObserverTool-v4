import pygame
import datetime
import time
import logging
import art
import replayApi
import configreader_new as configreader
import threading
from colorama import Fore
from PySide6.QtCore import *
import logging
logger = logging.getLogger(__name__)

### This version is based on the built in controller binds in league of legends

expiration_date = datetime.date(2025, 6, 15)
config = {
        'pos1':{'cameraPosition': {'x': 3000, 'y': 800, 'z': -15}, 'cameraRotation' : {'x': 322, 'y': 12, 'z': 0}},
        'pos2':{'cameraPosition': {'x': 4800, 'y': 550, 'z': 8300}, 'cameraRotation' : {'x': 0, 'y': 10, 'z': 0}}, 
        'pos3':{'cameraPosition': {'x': 13500, 'y': 930, 'z': 10350}, 'cameraRotation' : {'x': 350, 'y': 12, 'z': 0}}, 
        'pos4':{'cameraPosition': {'x': 11770, 'y': 285, 'z': 4620}, 'cameraRotation' : {'x': 270, 'y': 9, 'z': 0}},
        }
configName = "fly"


class ControllerSupport(threading.Thread): #for Controller
    pygame.init()
    joystick = None
    running = True

    jumpToLive = False
    hud = 0
    position = {'cameraPosition': {'x': 0, 'y': 0, 'z': 0}, 'cameraRotation' : {'x': 0, 'y': 0, 'z': 0}}
    x = 0
    y = 0
    z = 0
    lx = 0
    ly = 0
    lz = 0
    main = None

    def getConfig(self):
        return config
    
    def reloadConfig(self):
        global config
        config = configreader.initializeConfig(configName, config)      

    def quit(self):
        logger.info("Stopping Controller Loop")
        self.running = False
    
    #keybinds
    def adjustTime(self, amount):
        replayApi.send('127.0.0.1', 'playback', {'time': replayApi.get('127.0.0.1', 'playback', 'time') + amount})

    def setSpeed(self, speed):
        replayApi.send('127.0.0.1', 'playback', {'speed': speed})

    def initJoystick(self):
        pygame.joystick.quit()
        pygame.joystick.init()
        i = 0
        while i < pygame.joystick.get_count():
            logger.info("Controllers found: " + str(i) + " - " + pygame.joystick.Joystick(i).get_name())
            i += 1

        #logger.info(pygame.joystick.get_count())
        if pygame.joystick.get_count() > 0:
            self.joystick = pygame.joystick.Joystick(0)
            self.joystick.init()
            if self.joystick:
                logger.info("Joystick initialized")
                self.getCoords()
                self.movementMultiplier = config['slowMovementMultiplier']

    def jumpToPos(self, pos):
        logger.info("Jump to" + str(pos))
        self.x = config[pos]['cameraPosition']['x']
        self.y = config[pos]['cameraPosition']['y']
        self.z = config[pos]['cameraPosition']['z']
        self.lx = config[pos]['cameraRotation']['x']
        self.ly = config[pos]['cameraRotation']['y']
        self.lz = config[pos]['cameraRotation']['z']
        self.sendPosToApi(setFPSMode=True)

    def changePosition(self, pos):
        render = replayApi.get('127.0.0.1', 'render')
        newPos = {}
        newPos['cameraPosition'] = render['cameraPosition']
        newPos['cameraRotation'] = render['cameraRotation']
        if newPos != None: 
            config['pos'+(str)(pos)] = newPos
            configreader.writeConfig(configName, config)
            logger.info("Pos " + str(pos) + " is now " + str(newPos))
        else: logger.info("Couldn't save position")

    def sendPosToApi(self, setFPSMode=False):
        #data = self.position 
        data = {'cameraPosition': {'x': self.x, 'y': self.y, 'z': self.z}, 'cameraRotation' : {'x': self.lx, 'y': self.ly, 'z': self.lz}}
        if setFPSMode: data.update({'cameraMode': 'fps', 'fieldOfView': 50})
        replayApi.send('127.0.0.1', 'render', data)     


    def run(self):
        self.running = True
        cooldown = datetime.datetime.now()

        fast = False #for fast travel
        logger.info("Starting Loop")
        while self.running: #loop
            if self.joystick:
                pygame.event.pump()

                # A, B, X, Y, LB, RB Buttons
                actionPause = datetime.timedelta(milliseconds=200)
                if datetime.datetime.now() > cooldown:
                    if self.joystick.get_button(0): #A Button
                        None

                    if self.joystick.get_button(1): #B Button
                        None

                    if self.joystick.get_button(2): #X Button
                        self.mainWindow.replay.toggleHUD(1)
                        self.mainWindow.replay.toggleHealthBars()

                    if self.joystick.get_button(3): #Y Button
                        None

                    if self.joystick.get_button(4): # Left Bumper --> Slow Movement
                        None

                    if self.joystick.get_button(5): #Right Bumper --> Faster movement
                        None

                    if self.joystick.get_button(6): #Back button --> reset Coords for controller movement and controller movement speed
                        None

                    if self.joystick.get_button(7): 
                        None
                    
                    # get D-Pad
                    dpad = self.joystick.get_hat(0)
                    if dpad == (-1, 0):
                        self.jumpToPos("pos1")
                        cooldown = datetime.datetime.now() + actionPause

                    if dpad == (0, 1):
                        self.jumpToPos("pos2")
                        cooldown = datetime.datetime.now() + actionPause

                    if dpad == (1, 0):
                        self.jumpToPos("pos3")
                        cooldown = datetime.datetime.now() + actionPause
                        
                    if dpad == (0, -1):
                        self.jumpToPos("pos4")
                        cooldown = datetime.datetime.now() + actionPause      
            else:
                #logger.info("initialize")
                self.initJoystick()
                time.sleep(5)
            #time.sleep(0.01)
        logger.info("Loop Ended")

    #init
    def __init__(self, mainWindow):
        global config
        super().__init__()
        pygame.init()

        config = configreader.initializeConfig(configName, config)
        logger.info("-----------------------------------------")
        
        self.mainWindow = mainWindow

        self.thread = threading.Thread(target=self.run)

        #self.run()
# end of Class ControllerSupport

def welcomeMessage():
    textart = art.text2art("Dandelian's\nController")
    logger.info(textart)
    logger.info("-----------------------------------------")
    
if __name__ == '__main__':
    if datetime.date.today() > expiration_date:
        logger.info("Sorry, the program expired...")
    else:
        welcomeMessage()
        replayApi.createSSLverification()

        pw = input("Password: ")
        if pw == "janjan":
            try:
                #Controller Keybinds
                thread = ControllerSupport(None)
                thread.run()
            except Exception as e:
                logging.exception(e)
        else:
            logger.info("Wrong Password!")
    logger.info("Shutting down")
    time.sleep(5)
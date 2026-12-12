import replayApi
import art
import configreader_new as configreader
from pynput import keyboard
from termcolor import colored
import time
import json
import requests
import time
import logging
logger = logging.getLogger(__name__)

configName = "replay"

config = {
    '0.8SpeedKey':'',
    'syncKey':'',
    'syncToOBS1':'',
    'autoApply':False,
    'delay':5,
    'saveTimeKey':'',
    'jttKey':'',
    'jtt2Key':'',
    'cineHudKey':'',
    'obs1HudKey':'',
    'standardHudKey':'',
    'applySkyboxKey':'',
    'rotateSkyboxKey':'',
    'skyboxRotationOffset':0,
    '5sBackKey': '',
    'skyboxPath':'',
    'skyboxSequencePath':'',
    'skyboxSequenceLength':0,
    'skyboxSequenceStartKey':'',
    'skyboxSequenceFPS':10,
    'hudMode':'new',
    'announcerInNewHud':True,
    'killfeedInNewHud':True,
    'fakePauseKey':'',
    'killBannersKey':'',
    'syncBattlecraftHUD':'',
    'battlecraftOffset':-1,
    'battlecraftToken': '',
    'battlecraftURL': '',
    'test':''
}

class Replay():
    saveTime1 = 0.0
    saveTime2 = 0.0
    jumpToLive = False

    healthBars = 0 # 0 = all, 1 = no Minions, 2 = no minions/turrets, 3 = none
    hud = 0 # 0 = standard, 1 = off, 2 = Mode

    def on_press(self, key):
        #logger.info(key)
        try:
            k = key.char  # single-char keys
        except:
            k = key.name  # other keys
        if k == config['syncKey']:
            self.sync()
        if k == config['syncToOBS1']:
            self.mainWindow.syncToOBS1()
        if k == config['0.8SpeedKey']:
            self.setSpeed(0.8)
        if k == config['saveTimeKey']:
            self.saveTime()
        if k == config['jttKey']:
            self.jumpToTime()
        if k == config['jtt2Key']:
            self.jumpToTime(index=2)
        if k == config['cineHudKey']:
            self.cineHUD()
        if k == config['obs1HudKey']:
            self.toggleHUD(mode=1)
            self.toggleHealthBars(mode=4)
        if k == config['standardHudKey']:
            self.toggleHUD(mode=2)
        if k == config['5sBackKey']:
            self.jumpInTime(-5)            
        if k == config['applySkyboxKey']:
            self.changeSkybox()
        if k == config['rotateSkyboxKey']:
            self.rotateSkybox()
        if k == config['skyboxSequenceStartKey']:
            self.skyboxSequence()
        if k == config['fakePauseKey']:
            self.mainWindow.fakePause()
        if k == config['killBannersKey']:
            replayApi.send('127.0.0.1', 'render', {'banners': True})
            time.sleep(1)
            replayApi.send('127.0.0.1', 'render', {'banners': False})
        if k == config['syncBattlecraftHUD']:
            self.bcHud()

    def setSpeed(self, speed):
        data = {'speed': speed}
        replayApi.send('127.0.0.1', 'playback', data)
        logger.info("Speed: " + str(speed))

    # Applies a delay to the game (from live)
    # Delay is set in config
    def sync(self):
        time = replayApi.get('127.0.0.1', 'playback', 'length') 
        if time is not None:
            if not self.jumpToLive: time = time - int(config['delay'])
            data = {
                    'time': time,
                    'speed':1,
                    'paused':False
                }
            replayApi.send('127.0.0.1', 'playback', data)
            replayApi.send('127.0.0.1', 'render', {'applySequence':False})
            logger.info("Synced!")

    # when you press it it automatically pauses until the set delay is reached
    # NOT TESTED and not used
    def autoDelay(self):
        playback = replayApi.get('127.0.0.1', 'playback') 
        delayedTime = playback['length'] - int(config['delay'])
        if ['time'] > delayedTime:
            replayApi.send('127.0.0.1', 'playback', {'paused':True})
        else:
            replayApi.send('127.0.0.1', 'playback', {'paused':False})
            self.mainWindow.fakePause(False)

    def toggleSync(self, status=None):
        if status == None: 
            self.sync = not self.sync
        else: self.sync = status

    def togglePause(self, paused=None):
        if paused == None: paused = replayApi.get('127.0.0.1', 'playback', 'paused')
        logger.info("Pause " + str(paused))
        replayApi.send('127.0.0.1', 'playback', {'paused': paused})
        return paused

    def saveTime(self):
        time = replayApi.get('127.0.0.1', 'playback', 'time')
        if time and not (self.saveTime1 > time - 1  and self.saveTime1 < time + 1):
            self.saveTime2 = self.saveTime1
            self.saveTime1 = time
            logger.info("Saved Time " + str(self.saveTime1))

    def jumpToTime(self, index=1):
        logger.info("Jumping to time")
        if index == 1:
            logger.info(str(index))
            if self.saveTime1: 
                replayApi.send('127.0.0.1', 'playback', {'time':self.saveTime1})
                logger.info("Jump To Time " + str(self.saveTime1))
            else:
                logger.info("No Time saved.")

        if index == 2:
            if self.saveTime2: 
                replayApi.send('127.0.0.1', 'playback', {'time':self.saveTime2})
                logger.info("Jump To Time " + str(self.saveTime2))
            else:
                logger.info("No Time 2 saved.")


    def jumpInTime(self, amount):
        logger.info("Jumping " + str(amount) + " seconds")
        time = replayApi.get('127.0.0.1', 'playback', 'time')
        if time: time = time + amount
        replayApi.send('127.0.0.1', 'playback', {"time": time})

    def cineHUD(self):
        status = not replayApi.get('127.0.0.1', 'render', 'interfaceAll')
        data = {
                'interfaceAll': status,
                'healthBarChampions' : status,
                'healthBarStructures' : status,
                'healthBarWards' : status,
                'healthBarPets' : status,
                'healthBarMinions' : status,
                'fogOfWar': status,
                'skyboxPath': config['skyboxPath'],
                'floatingText': status
        }
        logger.info("HUD: Cinematic")
        replayApi.send('127.0.0.1', 'render', data)

    def toggleHUD(self, mode=99):
        if mode == 0: self.hud = 0
        elif mode == 1: self.hud = 1
        elif mode == 2: self.hud = 2 

        if self.mainWindow: self.mainWindow.ui.triggers.toggleHUDButtons(self.hud)
        if self.mainWindow: self.changeSkybox()

        if self.hud == 0:
            logger.info("HUD: off")
            data = {'interfaceAll': False, 'floatingText':False}
            self.hud = 1
        elif self.hud == 1:
            if config['hudMode'] == "new":
                logger.info("HUD: new")
                data = {
                    'floatingText':True,
                    'interfaceAll':True,
                    'interfaceReplay':True,
                    'interfaceScore':False,
                    'interfaceScoreboard':False,
                    'interfaceFrames':False,
                    'interfaceMinimap':True,
                    'interfaceTimeline':False,
                    'interfaceChat':False,
                    'interfaceTarget':True,
                    'interfaceQuests':False,
                    'interfaceAnnounce':config['announcerInNewHud'],
                    'interfaceKillCallouts':config['killfeedInNewHud'],
                    'interfaceNeutralTimers':False,
                    'depthOfFieldEnabled':False
                }
            elif config['hudMode'] == "old":
                logger.info("HUD: old")
                data = {
                    'floatingText':True,
                    'interfaceAll':True,
                    'interfaceReplay':True,
                    'interfaceScore':True,
                    'interfaceScoreboard':True,
                    'interfaceFrames':True,
                    'interfaceMinimap':True,
                    'interfaceTimeline':False,
                    'interfaceChat':False,
                    'interfaceTarget':True,
                    'interfaceQuests':False,
                    'interfaceAnnounce':True,
                    'interfaceKillCallouts':True,
                    'interfaceNeutralTimers':True,
                    'depthOfFieldEnabled':False
                }
            self.hud = 2
        elif self.hud == 2:
            logger.info("HUD: on")
            data = {
                'floatingText':True,
                'interfaceAll':True,
                'interfaceReplay':True,
                'interfaceScore':True,
                'interfaceScoreboard':False,
                'interfaceFrames':True,
                'interfaceMinimap':True,
                'interfaceTimeline':True,
                'interfaceChat':False,
                'interfaceTarget':True,
                'interfaceQuests':False,
                'interfaceAnnounce':True,
                'interfaceKillCallouts':True,
                'interfaceNeutralTimers':True
            }
            self.hud = 0 # All HUD no Scoreboard
        replayApi.send('127.0.0.1', 'render', data=data)

    def toggleHUDMode(self, mode=99):
        logger.info("HUDmode " + str(mode))
        if mode == 99: 
            if config['hudMode'] == 'new': mode = 1
            elif config['hudMode'] == 'old': mode = 0

        if mode==0: config['hudMode'] = 'new'
        elif mode==1: config['hudMode'] = 'old'
        configreader.writeConfig(configName, config)
        return config['hudMode']

    def toggleHealthBars(self, mode=99):
        if mode == 99:
            self.healthBars += 1
            if self.healthBars > 4:
                self.healthBars = 0
        elif self.healthBars == 2 and mode == 2:
            self.healthBars = 3
        else:
            self.healthBars = mode


        if self.healthBars == 0: # None
            logger.info("Healthbars: None")
            data = {
                'healthBarMinions': False,
                'healthBarPets': False,
                'healthBarWards': False,
                'healthBarStructures': False,
                'healthBarChampions': False,
                'floatingText':False
            }
            replayApi.send('127.0.0.1', 'render', data)
        elif self.healthBars == 1: # only Champs
            logger.info("Healthbars: Champions")
            data = {
                'healthBarMinions': False,
                'healthBarPets': False,
                'healthBarWards': False,
                'healthBarStructures': False,
                'healthBarChampions': True,
                'floatingText':False
            }
        elif self.healthBars == 2: # CHamps and Minions
            logger.info("Healthbars: Champions and Minions")
            data = {
                'healthBarMinions': True,
                'healthBarPets': False,
                'healthBarWards': False,
                'healthBarStructures': False,
                'healthBarChampions': True,
                'floatingText':False
            }
        elif self.healthBars == 3: # Champs and Towers
            logger.info("Healthbars: Champions and Towers")
            data = {
                'healthBarMinions': False,
                'healthBarPets': False,
                'healthBarWards': False,
                'healthBarStructures': True,
                'healthBarChampions': True,
                'floatingText':False
            }
        elif self.healthBars == 4: # All
            logger.info("Healthbars: All")
            data = {
                'healthBarMinions': True,
                'healthBarPets': True,
                'healthBarWards': True,
                'healthBarStructures': True,
                'healthBarChampions': True,
                'floatingText':True
            }

        if self.mainWindow: self.mainWindow.ui.triggers.toggleHealthBarButtons(self.healthBars)
        replayApi.send('127.0.0.1', 'render', data)
   
    def changeSkybox(self):
        logger.info("Changing Skybox to " + config['skyboxPath'])
        replayApi.send('127.0.0.1', 'render', {'skyboxPath':config['skyboxPath']})

    def rotateSkybox(self):
        rot = replayApi.get('127.0.0.1', 'render', 'cameraRotation')
        if rot != None:
            logger.info("Rotating Skybox: " + str(rot['x']))
            skyboxRotation = rot['x'] + config['skyboxRotationOffset']
            replayApi.send('127.0.0.1', 'render', {'skyboxRotation': skyboxRotation})
        
    def skyboxSequence(self):
        logger.info("Rolling Skybox Sequence")
        path = config['skyboxSequencePath']
        for i in range(config['skyboxSequenceLength']):
            ipath = path + "_" + str(i) + ".dds"
            #logger.info(ipath)
            replayApi.send('127.0.0.1', 'render', {'skyboxPath':ipath})
            time.sleep(1/config['skyboxSequenceFPS'])

    def changeConfig(self, param, data):
        if config[param] != data:
            logger.info("Keybinds: Set " + param + " to " + str(data))
            config[param] = data
            configreader.writeConfig(configName, config)

    def getConfig(self):
        return config

    def reloadConfig(self):
        global config
        config = configreader.initializeConfig(configName, config)   

    def bcHud(self):
        igtime = replayApi.get('127.0.0.1', 'playback', 'time')
        if igtime != None:
            igtime = (int)(igtime)
            igtime = igtime - config['battlecraftOffset']
            m = 0
            while igtime > 60:
                igtime = igtime - 60
                m = m + 1
            if igtime < 10:
                res = (str)(m) + ":0" + (str)(igtime)
            else:
                res = (str)(m) + ":" + (str)(igtime)

            data = {"command": "dvr_sync", "clock": res, "auth_token": config['battlecraftToken']}
            requests.post(config['battlecraftURL'], headers={'Content-Type':'application/json'}, data=json.dumps(data))
            logger.info("Sync Battlecraft HUD, time: " + str(res))
            time.sleep(0.2)
            data = {"command": "dvr_resume", "ignore_pause": "0", "auth_token": config['battlecraftToken']}
            requests.post(config['battlecraftURL'], headers={'Content-Type':'application/json'}, data=json.dumps(data))

    def start(self, standalone=False):
        global config
        logger.info("-----------------------------------------")
        listener = keyboard.Listener(on_press=self.on_press, daemon=True)
        logger.info(">>>starting Keybinds listener")
        listener.start()
        if standalone: listener.join()

    def __init__(self, mainWindow, standalone=False):
        global config
        replayApi.createSSLverification()
        config = configreader.initializeConfig(configName, config)
        self.mainWindow = mainWindow
        self.start(standalone)

def welcomeMessage():
    textart = art.text2art("Dandelian's\nReplay")
    logger.info(textart)
    ("-----------------------------------------")

if __name__ == '__main__':
    welcomeMessage()
    replay = Replay(standalone=True)
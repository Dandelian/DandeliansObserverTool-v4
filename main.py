import sys
import fly
from replayModule import Replay
from ui_flyWindow import *
import windowTriggers
import replayApi
import obsWebsocket
import obsWebsocketJOHANNES
import networksocket
import networkclient
import midiPedal
import os
import json
from datetime import datetime
import logging
logger = logging.getLogger(__name__)

class MainWindow(QMainWindow): 
    controller = None
    
    def __init__(self):
        QMainWindow.__init__(self)
        logpath = os.path.expanduser("~\\Documents\\DandeliansController\\logs\\")
        if not os.path.exists(logpath):
            os.mkdir(logpath)
        logging.basicConfig(filename=logpath + datetime.now().strftime('%H_%M_%d_%m_%Y.log'), level=logging.DEBUG)

        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(logging.DEBUG)
        sys.excepthook = lambda type, value, tb: logger.exception(value)

        logger.addHandler(handler)

        self.ui = Ui_mainWindow()
        self.ui.setupUi(self)

        self.show()

        self.ui.triggers = windowTriggers.WindowTriggers(self.ui, self)
        self.setFixedSize(self.size())

        self.activateModules()

    # this needs to be run after getting information from the Licence
    def activateModules(self):

        self.ws = obsWebsocket.OBSWebsocket()
        self.johannes = obsWebsocketJOHANNES.OBSWebsocket()

        self.replay = Replay(self)
        self.ui.triggers.configToKeybinds(self.replay.getConfig())

        self.controller = fly.ControllerSupport(self)

        self.pedal = midiPedal.MidiPedal(self)

        self.networkServer = networksocket.NetworkSocket(self)
            
        self.networkServer.thread.start()

        self.networkClient = networkclient.NetworkClient()
        self.ui.triggers.getNetworkToKeybinds(self.networkClient.getConfig())

    def reloadConfigs(self):
        self.replay.reloadConfig()
        self.ui.triggers.configToKeybinds(self.replay.getConfig())

        self.controller.reloadConfig()
        self.ui.triggers.getConfigtoSliders(self.controller.getConfig())

        self.pedal.reloadConfig()

    #COntroller Stuff
    def startController(self):
        self.controller.run() # only if thread is defined in fly.__init__()
        #controllerThread = threading.Thread(target=self.controller.run)
        #controllerThread.start()

    def stopController(self):
        self.controller.quit()

    def toggleHUDMode(self, mode=99):
        hudmode = self.replay.toggleHUDMode(mode)
        self.ui.triggers.toggleHUDMode(hudmode)

    def syncToOBS1(self):
        logger.info("sync to obs1")
        playback = self.networkClient.request("replayApirequest", "playback")
        if playback != None:
            try:
                replayApi.send('127.0.0.1', 'playback', playback)
            except: 
                logger.info("Invalid response from OBS1: " + json.dumps(playback))
        else:
            logger.info("OBS1 returned nothing...sadge")

    faked = False
    def fakePause(self):
        if self.ws.authenticated:
            self.faked = not self.faked
            logger.info("Faking Pause" + self.faked.__str__())
            self.ws.fakePauseScreen(self.faked) #self.replay.togglePause())
            self.replay.togglePause(self.faked)

    """def quit(self):
        self.controller.quit()
        sys.exit()
        self.controller.join()"""

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
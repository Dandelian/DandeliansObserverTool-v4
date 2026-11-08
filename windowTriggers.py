
from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QFrame, QGroupBox, QKeySequenceEdit,
    QLabel, QMainWindow, QPushButton, QSizePolicy,
    QSlider, QStatusBar, QTextEdit, QWidget)
from pygrabber.dshow_graph import FilterGraph
import configreader_new as configreader
import logging
logger = logging.getLogger(__name__)

# in flyWindow:
# import windowTriggers
#
# at the end of setupUI() 
#        self.triggers = windowTriggers.WindowTriggers(self, mainWindow)


class WindowTriggers():    #copy from here

    version = "v3.6"
    windowName = "Dandelian's Observer Tool"
    styleSheetButtonSelected = u"background-color: rgb(85, 85, 255);"
    styleSheetButtonSelected1 = u"background-color: rgb(255, 85, 85);"

    styleSheetButtonNot = u"background-color: rgba(85, 85, 255, 50);"

    controllerActivated = False
    hideTFactivated = False
    autoApply = False
    socketActive = False
    pedalActivated = False
    
    def __init__(self, pWindow, pMainWindow):
        self.window = pWindow
        self.mainWindow = pMainWindow
        self.addTriggers()

    def addTriggers(self):
        self.mainWindow.setObjectName(u"SafariCam")
        self.window.lVersion.setText(self.version)
        self.mainWindow.setWindowTitle(QCoreApplication.translate("mainWindow", self.windowName, None))


        self.window.bOpenConfig.clicked.connect(lambda: configreader.openConfig())
        self.window.bReloadConfig.clicked.connect(lambda: self.mainWindow.reloadConfigs())
        self.window.bNothing.clicked.connect(lambda: self.mainWindow.getApiRequest())
    #Controller Triggers
        self.window.bHUD_none.clicked.connect(lambda: self.mainWindow.replay.toggleHUD(0))
        self.window.bHUD_mode.clicked.connect(lambda: self.mainWindow.replay.toggleHUD(1))
        self.window.bHUD_all.clicked.connect(lambda: self.mainWindow.replay.toggleHUD(2))
        self.window.bHB_none.clicked.connect(lambda: self.mainWindow.replay.toggleHealthBars(0))
        self.window.bHB_champs.clicked.connect(lambda: self.mainWindow.replay.toggleHealthBars(1))
        self.window.bHB_Tower.clicked.connect(lambda: self.mainWindow.replay.toggleHealthBars(2))
        self.window.bHB_all.clicked.connect(lambda: self.mainWindow.replay.toggleHealthBars(4))
        self.window.bHUD_changeMode.clicked.connect(lambda: self.mainWindow.toggleHUDMode(99))
        self.window.bActivateController.clicked.connect(lambda: self.activateController())


        self.window.bHUD_changeMode.setStyleSheet(self.styleSheetButtonSelected)
        self.window.bHUD_all.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHUD_mode.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHUD_none.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHB_none.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHB_all.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHB_champs.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHB_Tower.setStyleSheet(self.styleSheetButtonNot)
        self.window.bSync.setStyleSheet(self.styleSheetButtonNot)
        self.window.bActivateController.setStyleSheet("")

        self.window.bPos1.setStyleSheet(self.styleSheetButtonNot)
        self.window.bPos2.setStyleSheet(self.styleSheetButtonNot)
        self.window.bPos3.setStyleSheet(self.styleSheetButtonNot)
        self.window.bPos4.setStyleSheet(self.styleSheetButtonNot)

        #Positions
        self.window.bPos1.clicked.connect(lambda: self.mainWindow.changePosition(1))
        self.window.bPos2.clicked.connect(lambda: self.mainWindow.changePosition(2))
        self.window.bPos3.clicked.connect(lambda: self.mainWindow.changePosition(3))
        self.window.bPos4.clicked.connect(lambda: self.mainWindow.changePosition(4))

        #Pedal Triggers
        #self.window.cPedalSelector.currentIndexChanged.connect(lambda: self.mainWindow.pedal.changeMidiDevice()) ## Moved to midiPedal.py 
        self.window.bActivatePedal.clicked.connect(lambda: self.mainWindow.pedal.toggleActive())
        #self.window.cPedalSelector.activated.connect(lambda: self.refreshPedal()) # only triggers afrter selection, not when opening

        #Keybinds Triggers
        self.window.k08Speed.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.k08Speed))
        self.window.kSync.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kSync))
        self.window.kSyncToOBS1.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kSyncToOBS1))
        self.window.kSaveTime.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kSaveTime))
        self.window.kJumpToTime.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kJumpToTime))
        self.window.kJumpToTime_2.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kJumpToTime_2))
        self.window.kCineHud.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kCineHud))
        self.window.k5sBack.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.k5sBack))
        self.window.kObs1Hud.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kObs1Hud))
        self.window.kStandardHud.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kStandardHud))
        self.window.kAllpySkybox.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kAllpySkybox))
        self.window.kRSkybox.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kRSkybox))
        self.window.kSkyboxSequence.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kSkyboxSequence))
        self.window.kFakePausescreen.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kFakePausescreen))
        self.window.kKillBanners.keySequenceChanged.connect(lambda: self.changeKeybinds(self.window.kKillBanners))

        self.window.tSkyboxPath.textChanged.connect(lambda:   self.mainWindow.replay.changeConfig('skyboxPath', self.window.tSkyboxPath.toPlainText()))
        self.window.sSkyboxRotationOffset.valueChanged.connect(lambda:   self.skyboxRotChanged(self.window.sSkyboxRotationOffset.value()))
        self.window.bApplySkybox.clicked.connect(lambda:   self.mainWindow.changeSkybox())
        self.window.tDelay.textChanged.connect(lambda: self.mainWindow.replay.changeConfig("delay", self.window.tDelay.toPlainText()))

        self.window.bClear.clicked.connect(lambda: self.clearKeybinds(self.window.k08Speed))
        self.window.bClear_2.clicked.connect(lambda: self.clearKeybinds(self.window.kSync))
        self.window.bClear_3.clicked.connect(lambda: self.clearKeybinds(self.window.kSyncToOBS1))
        self.window.bClear_4.clicked.connect(lambda: self.clearKeybinds(self.window.kSaveTime))
        self.window.bClear_5.clicked.connect(lambda: self.clearKeybinds(self.window.kJumpToTime))
        self.window.bClear_6.clicked.connect(lambda: self.clearKeybinds(self.window.kJumpToTime_2))
        self.window.bClear_7.clicked.connect(lambda: self.clearKeybinds(self.window.kCineHud))
        self.window.bClear_8.clicked.connect(lambda: self.clearKeybinds(self.window.kObs1Hud))
        self.window.bClear_9.clicked.connect(lambda: self.clearKeybinds(self.window.kStandardHud))
        self.window.bClear_10.clicked.connect(lambda: self.clearKeybinds(self.window.kAllpySkybox))
        self.window.bclear_RSkybox.clicked.connect(lambda: self.clearKeybinds(self.window.kRSkybox))
        self.window.bClear_SkyboxSequence.clicked.connect(lambda: self.clearKeybinds(self.window.kSkyboxSequence))
        self.window.bClear_11.clicked.connect(lambda: self.clearKeybinds(self.window.k5sBack))
        self.window.bClear_FakePausescreen.clicked.connect(lambda: self.clearKeybinds(self.window.kFakePausescreen))
        self.window.bClear_KillBanners.clicked.connect(lambda: self.clearKeybinds(self.window.kKillBanners))

        self.window.bActivateSocket.clicked.connect(lambda: self.activateSocket())

        self.window.tIp.textChanged.connect(lambda: self.mainWindow.networkClient.changeConfig('obs1Ip', self.window.tIp.toPlainText()))
        self.window.tPort.textChanged.connect(lambda: self.mainWindow.networkClient.changeConfig('port', self.window.tPort.toPlainText()))

    """#hides disabled Modules 
    def activateModules(self, fly=False, replay=False, chrono=False, hideTF=False):
        activeModules = 0
        if fly: 
            self.window.fController.show()
            activeModules += 1
        else: self.window.fController.hide()

        if replay:
            self.window.fReplay.setGeometry(QRect(10 + activeModules * 360, 20, 351, 451))
            if not fly:
                self.window.fReplay.setGeometry(QRect(10, 20, 351, 451))
            else: self.window.fReplay.setGeometry(QRect(370, 20, 351, 451
            self.window.fReplay.show()
            activeModules += 1
        else: self.window.fReplay.hide()

        self.mainWindow.setFixedSize(10 + activeModules * 360, 491) # 10 pixels of space on the left, then 350 pixels for each panel plus 10 pixels space on the right of each panel
        """
    def clearKeybinds(self, key):
        key.clear()

#Controiller
    def activateController(self):
        if self.controllerActivated:
            logger.info("deactivating Controller")
            self.mainWindow.stopController()
            self.window.bActivateController.setStyleSheet("")
            self.window.bActivateController.setText("Off")
            self.controllerActivated = False
        else:
            logger.info("activating Controller")
            self.window.bActivateController.setStyleSheet(self.styleSheetButtonSelected1)
            self.window.bActivateController.setText("On")
            self.controllerActivated = True  
            self.mainWindow.startController()

    def toggleDelayButton(self, mode):
        if mode == 1:
            self.window.bToggleLive.setText(QCoreApplication.translate("MainWindow", u"Live", None))
            self.window.bToggleLive.setStyleSheet(self.styleSheetButtonSelected1)
        elif mode == 0:
            self.window.bToggleLive.setText(QCoreApplication.translate("MainWindow", u"Delay", None))
            self.window.bToggleLive.setStyleSheet(self.styleSheetButtonSelected)

    def toggleHUDButtons(self, mode):
        self.window.bHUD_all.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHUD_mode.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHUD_none.setStyleSheet(self.styleSheetButtonNot)
        if mode == 0: self.window.bHUD_none.setStyleSheet(self.styleSheetButtonSelected)
        elif mode == 1: self.window.bHUD_mode.setStyleSheet(self.styleSheetButtonSelected)
        elif mode == 2: self.window.bHUD_all.setStyleSheet(self.styleSheetButtonSelected)

    def toggleHealthBarButtons(self, mode):
        self.window.bHB_none.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHB_all.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHB_champs.setStyleSheet(self.styleSheetButtonNot)
        self.window.bHB_Tower.setStyleSheet(self.styleSheetButtonNot)
        if mode == 0: self.window.bHB_none.setStyleSheet(self.styleSheetButtonSelected)
        elif mode == 1: self.window.bHB_champs.setStyleSheet(self.styleSheetButtonSelected)
        elif mode == 2: 
            self.window.bHB_Tower.setStyleSheet(self.styleSheetButtonSelected)
            self.window.bHB_Tower.setText(QCoreApplication.translate("MainWindow", u"Minions", None))
        elif mode == 3: 
            self.window.bHB_Tower.setStyleSheet(self.styleSheetButtonSelected1)
            self.window.bHB_Tower.setText(QCoreApplication.translate("MainWindow", u"Tower", None))
        elif mode == 4: 
            self.window.bHB_all.setStyleSheet(self.styleSheetButtonSelected)
            self.window.bHB_Tower.setText(QCoreApplication.translate("MainWindow", u"Minions", None))

  
    def toggleHUDMode(self, mode="new"):
        self.window.bHUD_changeMode.setText(mode)
        if mode == "new":
            self.window.bHUD_changeMode.setStyleSheet(self.styleSheetButtonSelected)
        elif mode == "old":
            self.window.bHUD_changeMode.setStyleSheet(self.styleSheetButtonSelected1)

#Keybinds
    def changeKeybinds(self, key):
        key.setEnabled(False)
        key.setEnabled(True)
        if key == self.window.k08Speed: 
            self.mainWindow.replay.changeConfig('0.8SpeedKey', self.window.k08Speed.keySequence().toString().lower())
        if key == self.window.kSync: 
            self.mainWindow.replay.changeConfig('syncKey', self.window.kSync.keySequence().toString().lower())
        if key == self.window.kSyncToOBS1: 
            self.mainWindow.replay.changeConfig('syncToOBS1', self.window.kSyncToOBS1.keySequence().toString().lower())
        if key == self.window.kSaveTime: 
            self.mainWindow.replay.changeConfig('saveTimeKey', self.window.kSaveTime.keySequence().toString().lower())
        if key == self.window.kJumpToTime: 
            self.mainWindow.replay.changeConfig('jttKey', self.window.kJumpToTime.keySequence().toString().lower())
        if key == self.window.kJumpToTime_2: 
            self.mainWindow.replay.changeConfig('jtt2Key', self.window.kJumpToTime_2.keySequence().toString().lower())
        if key == self.window.kCineHud: 
            self.mainWindow.replay.changeConfig('cineHudKey', self.window.kCineHud.keySequence().toString().lower())
        if key == self.window.kObs1Hud: 
            self.mainWindow.replay.changeConfig('obs1HudKey', self.window.kObs1Hud.keySequence().toString().lower())
        if key == self.window.kStandardHud: 
            self.mainWindow.replay.changeConfig('standardHudKey', self.window.kStandardHud.keySequence().toString().lower())    
        if key == self.window.k5sBack: 
            self.mainWindow.replay.changeConfig('5sBackKey', self.window.k5sBack.keySequence().toString().lower())
        if key == self.window.kFakePausescreen: 
            self.mainWindow.replay.changeConfig('fakePauseKey', self.window.kFakePausescreen.keySequence().toString().lower())
        if key == self.window.kKillBanners: 
            self.mainWindow.replay.changeConfig('killBannersKey', self.window.kKillBanners.keySequence().toString().lower())
        if key == self.window.kAllpySkybox: 
            self.mainWindow.replay.changeConfig('applySkyboxKey', self.window.kAllpySkybox.keySequence().toString().lower())
        if key == self.window.kRSkybox: 
            self.mainWindow.replay.changeConfig('rotateSkyboxKey', self.window.kRSkybox.keySequence().toString().lower())
        if key == self.window.kSkyboxSequence: 
            self.mainWindow.replay.changeConfig('skyboxSequenceStartKey', self.window.kSkyboxSequence.keySequence().toString().lower())
    
    def skyboxRotChanged(self, value):
        self.mainWindow.replay.changeConfig('skyboxRotationOffset', value)
        self.window.lSkyboxRoationOffset_value.setText(str(value))

    def configToKeybinds(self, config):
        self.window.k08Speed.setKeySequence(config['0.8SpeedKey'])
        self.window.kSync.setKeySequence(config['syncKey'])
        self.window.kSyncToOBS1.setKeySequence(config['syncToOBS1'])
        self.window.kSaveTime.setKeySequence(config['saveTimeKey'])  
        self.window.kJumpToTime.setKeySequence(config['jttKey'])  
        self.window.kJumpToTime_2.setKeySequence(config['jtt2Key'])  
        self.window.kCineHud.setKeySequence(config['cineHudKey'])  
        self.window.kObs1Hud.setKeySequence(config['obs1HudKey'])
        self.window.kStandardHud.setKeySequence(config['standardHudKey'])
        self.window.k5sBack.setKeySequence(config['5sBackKey']) 
        self.window.kFakePausescreen.setKeySequence(config['fakePauseKey']) 
        self.window.kKillBanners.setKeySequence(config['killBannersKey']) 
        self.window.kAllpySkybox.setKeySequence(config['applySkyboxKey'])  
        self.window.kRSkybox.setKeySequence(config['rotateSkyboxKey'])  
        self.window.kSkyboxSequence.setKeySequence(config['skyboxSequenceStartKey'])  
        self.window.tSkyboxPath.setText((str)(config['skyboxPath']))
        self.window.sSkyboxRotationOffset.setValue(config['skyboxRotationOffset'])
        self.window.lSkyboxRoationOffset_value.setText(str(config['skyboxRotationOffset']))
        self.window.tDelay.setText((str)(config['delay']))
        self.toggleHUDMode(mode=config['hudMode'])

# Network
    def getNetworkToKeybinds(self, config):
        self.window.tIp.setText(config['obs1Ip'])
        self.window.tPort.setText((str)(config['port']))

    def activateSocket(self):
        if not self.socketActive:
            #self.mainWindow.networkClient.connect()
            self.mainWindow.networkClient.ping()
            self.socketActive = True
            self.window.bActivateSocket.setStyleSheet(self.styleSheetButtonSelected)
            self.window.bActivateSocket.setText("On")
        else :
            #self.mainWindow.networkClient.disconnect()
            self.mainWindow.networkClient.ping()
            self.socketActive = False
            self.window.bActivateSocket.setStyleSheet("")            
            self.window.bActivateSocket.setText("Off")

    def refreshPedal(self):
        logger.info("Menu opened")
        self.mainWindow.pedal.initMidiDevices()

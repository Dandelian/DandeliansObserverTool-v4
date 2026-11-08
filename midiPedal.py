import rtmidi
import replayApi
import configreader_new as configreader
import threading
import logging
logger = logging.getLogger(__name__)

configName = "midiPedal"
config = {
    'ccbuffer': 8, ### buffer to min and max values 
    'minSpeed': 0.15
}

class MidiPedal():
    midiin = rtmidi.RtMidiIn()
    active = False

    def cctospeed(self, cc):
        map = cc / (127 - config['ccbuffer'])
        rev = 1 - map + (config['ccbuffer']/127)
        if rev > 1: rev = 1
        if rev < 0: 
            rev = 0
            logger.info("CC Calc < 0, please fix shit")
        speed = rev**0.5
        
        if speed < config['minSpeed']: speed = config['minSpeed'] # limit the minimum speed
        return speed

    def print_message(self, midi):
        if midi.isController():
            value = midi.getControllerValue()

            self.mainWindow.ui.lPedalValue.setText(str(value))

            data = {'speed': self.cctospeed(value), 'paused': False}
            replayApi.send('127.0.0.1', 'playback', data)

    def testCCValues(self):
        logger.info("testcc")
        for i in range(127):
            logger.info(str(i) + str(self.cctospeed(i)))

    def reloadConfig(self):
        global config
        config = configreader.initializeConfig(configName, config)      

    def initMidiDevices(self):
        logger.info("Reading Midi Devices")
        #self.mainWindow.ui.cPedalSelector.clear()

        ports = range(self.midiin.getPortCount())
        if ports:
            for i in ports:
                logger.info(self.midiin.getPortName(i))
                self.mainWindow.ui.cPedalSelector.addItem(self.midiin.getPortName(i))

            selectedIndex = self.mainWindow.ui.cPedalSelector.currentIndex()

            logger.info("Opening port")#, selectedIndex) 
            self.midiin.openPort(selectedIndex)

            self.mainWindow.ui.cPedalSelector.currentIndexChanged.connect(lambda: self.mainWindow.pedal.changeMidiDevice())

        else:

            logger.info('NO MIDI INPUT PORTS!')
            #testCCValues()

    def changeMidiDevice(self):
        self.midiin.closePort()

        selectedIndex = self.mainWindow.ui.cPedalSelector.currentIndex()
        if selectedIndex > 0:
            selectedIndex=-1
        
            logger.info("Changing Midi Device to" + str(selectedIndex)) 
            self.midiin.openPort(selectedIndex)

    def stop(self):
        self.active = False
        self.thread = threading.Thread(target=self.pedalThread, daemon=True)
        self.mainWindow.ui.bActivatePedal.setText("Off")
        self.mainWindow.ui.bActivatePedal.setStyleSheet("")

    def start(self):
        self.thread.start()
        self.mainWindow.ui.bActivatePedal.setText("On")
        self.mainWindow.ui.bActivatePedal.setStyleSheet(self.mainWindow.ui.triggers.styleSheetButtonSelected)
        self.active = True

    def toggleActive(self):
        if self.active: self.stop()
        else: self.start()

    def pedalThread(self):
        logger.info(">>>Starting Pedal")
        while self.active:
            m = self.midiin.getMessage(100) # some timeout in ms
            if m:
                self.print_message(m)
        logger.info(">>>Stopping Pedal")

    def __init__(self, mainWindow):
        global config

        self.mainWindow = mainWindow
        config = configreader.initializeConfig(configName, config)

        self.initMidiDevices()

        self.thread = threading.Thread(target=self.pedalThread, daemon=True)
import socket
import replayApi
import configreader_new as configreader
import threading
import json
import network
import logging
logger = logging.getLogger(__name__)

configName = "networkSocket"
config = {
    'port': 8000,
}
buffersize = 1024


class NetworkSocket():
    def create_socket(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(('0.0.0.0', config['port']))
        while True:
            s.listen(5)
            logger.info(f"Socket is listening on {'localhost'}:{config['port']}")
            c, addr = s.accept()
            logger.info(f"Got connection from {addr}")
            self.connected = True
            while self.connected:
                try:
                    rcv = ""
                    rcv = c.recv(buffersize).decode()
                    if rcv != "": logger.info("Server received: " + rcv)
                    close = True
                except: 
                    self.connected = False
                    logger.info("Connection lost")
                    break
                """if "POST" in rcv:
                    close = False
                    rcv = rcv[rcv.index('{'):rcv.index('}')+1]
                    rcv = json.loads(rcv)
                    logger.info("JSON: " + rcv)"""
                try:
                    rcv = json.loads(rcv)
                    self.api(c, rcv['id'], rcv['message'])
                except:
                    logger.info("Could not use the message we received lul")

                if close:  
                    c.close()
                    self.connected = False

    def api(self, c, id, message):
        if id == "replayApirequest":
            logger.info("request received")
            data = replayApi.get('127.0.0.1', message)
            #time.sleep(5)
            c.send(network.message(id, data))
            logger.info("request answered: " + id + str(data))
            
        if id == "ping":
            c.send(network.message("ping", "pong"))
            logger.info("pong")

        if id == 'test':
            logger.info('Received Test ' + message)
        
        if id == 'syncToObs1':
            self.main.syncToOBS1()

        if id == "delay":
            self.main.replay.sync()

        if id == 'saveTime':
            self.main.replay.saveTime()

        if id == 'jumpToTime':
            self.main.replay.jumpToTime(index=(int)(message))

        if id == 'changeHud':
            self.main.replay.toggleHUD(mode=(int)(message))
            
        if id == 'changeHealthBars':
            self.main.replay.toggleHealthBars(mode=(int)(message))

        if id == 'fakePause':
            self.main.fakePause()

        if id == 'skyboxSequence':
            self.main.replay.skyboxSequence()

        if id == '5sback':
            self.main.replay.jumpInTime(-5)

        if id == 'fakePause':
            self.main.fakePause()

        if id == 'killBanners':
            if (str)(message).lower().__contains__("true"):
                replayApi.send('127.0.0.1', 'render', {'banners': True})
            else: replayApi.send('127.0.0.1', 'render', {'banners': False})
        
        if id == 'fogOfWar':
            if (str)(message).lower().__contains__("true"):
                replayApi.send('127.0.0.1', 'render', {'fogOfWar': True})
            else: replayApi.send('127.0.0.1', 'render', {'fogOfWar': False})

        if id == 'depthOfField':
            if (str)(message).lower().__contains__("true"):
                replayApi.send('127.0.0.1', 'render', {'depthOfFieldEnabled': True})
            else: replayApi.send('127.0.0.1', 'render', {'depthOfFieldEnabled': False})

    def changeConfig(self, param, data):
        logger.info("Keybinds: Set " + param + " to " + str(data))
        config[param] = data
        configreader.writeConfig(configName, config)

    def getConfig(self):
        return config

    def reloadConfig(self):
        config = configreader.initializeConfig(configName, config)      

    def __init__(self, main):
        global config
        self.main = main
        replayApi.createSSLverification()
        config = configreader.initializeConfig(configName, config)
        self.thread = threading.Thread(target=self.create_socket, daemon=True)
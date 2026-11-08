import socket
import replayApi
import configreader_new as configreader
from time import sleep
from network import message
import json
import logging
logger = logging.getLogger(__name__)

configName = "networkClient"
config = {
    'port': 8000,
    'obs1Ip':''
}
buffersize = 256

class NetworkClient():
    def connect(self):
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        logging.info("Connecting to " + config['obs1Ip'] + config['port'])
        #try:
        self.client_socket.connect((config['obs1Ip'], int(config['port'])))  # Connect to the server
        logger.info("Connected to Server!")
        #except Exception as e: 
        #    logger.info("Connection Failed" + e.__str__())

    def disconnect(self):
        logger.info("disconnecting from server")
        self.client_socket.close()

    def request(self, id, sendData, notes=None):
        try:
            self.connect()
            self.client_socket.send(message(id, sendData, notes))
            logger.info("Client Sent: " + sendData)
            data = json.loads(self.client_socket.recv(buffersize))
            logger.info("client received: " + json.dumps(data))
            while(data['id'] != id):
                logger.info("Skipping ID: " + data['id'])
                data = self.client_socket.recv(buffersize)

            try:
                self.disconnect()
            except:
                logger.info("connection is already disconnected")

            logger.info(f"Server response: {data}")
            return data['message']
        except Exception as e:
            logger.info('Error sending Request - ' + e.__str__())

    def responses(data):
        None

    def ping(self):
        self.connect()
        self.client_socket.send(message("ping", "ping"))
        logger.info("Client send: ping")

    def changeConfig(self, param, data):
        logger.info("Keybinds: Set " + param + " to " + str(data))
        config[param] = data
        configreader.writeConfig(configName, config)

    def getConfig(self):
        return config

    def reloadConfig(self):
        config = configreader.initializeConfig(configName, config)      

    def __init__(self):
        global config
        replayApi.createSSLverification()
        config = configreader.initializeConfig(configName, config)
        #self.connect()

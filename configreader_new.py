import os
import json
import time
import webbrowser
from termcolor import colored
import logging
logger = logging.getLogger(__name__)

configPath = os.path.expanduser("~\\Documents\\DandeliansController\\config.json") 

def writeConfig(configName, config, path=configPath):
    if not os.path.exists(path.replace("config.json","")):
        os.mkdir(path.replace("config.json",""))

    printConfig = readConfig("all", path)
    if not printConfig: printConfig = {}
    printConfig[configName] = config
    
    with open(path, "w") as outfile:
        json.dump(printConfig, outfile, indent=2)
        logger.info("Created new Config file at " + path)

def readConfig(configName, path):
    if os.path.exists(path):
        with open(path, 'r') as openfile:
            config = json.load(openfile)
        if configName == "all": return config
        if configName in config: return config[configName]

def checkConfig(c1, c2):
    if len(c1) == len(c2): return True
    logger.info("Config has changed")
    return False

def initializeConfig(configName, defConfig, path=configPath):
    logger.info("------" + configName + " config ------")

    config = readConfig(configName, path)
    if config:
        if not checkConfig(config, defConfig): 
            #config = defConfig
            x = config
            config = defConfig | x
            writeConfig(configName, config, path) 
        for c in config:
            if config[c] == "": logger.info("No " + c + " set. Please set in Config file. Config Path: " + path)
            elif "Key" in c: logger.info("Listening to " + c + ": " + config[c])
            else: logger.info("" + c + ": " + str(config[c]))
        return config
    else:
        logger.info("No Config found!")
        time.sleep(5)
        writeConfig(configName, defConfig, path) 
        return initializeConfig(configName, defConfig)
    
def openConfig(path=configPath):
    webbrowser.open(path)
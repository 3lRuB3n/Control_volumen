from busio import UART
import board, digitalio as dio
from time import sleep as sl

env = print # se cambiará por uart.write o como sesa, ya se verá
rec = input # se cambiará por lee_linea
uart = None

def lee_linea():
    #data = uart.readline()
    if(data == None): return data
    data_string = ''.join([chr(b) for b in data]) #se pasa a string
    return data_string.strip()

def handshake():
    env("PING")
    for x in range(31):
        data = rec()
        if (data=="PONG"):
            return 0
        
        if (x%6 == 5):
            env("PING")
            
        sl(0.2) #puede que interese quitarlo por el timeout de uart, que es de 0.2 tb. ya se verá cuando se ponga a andar     
    return 1
    

def envia_macs(recep):
    if envia_certif("CLR", "OK:CLR"):
        return 1
    for i in recep:
        if envia_certif(f"ADD:{i.letra}:{'W' if i.dir == 'wled' else 'M'}:{i.mac}", f"OK:{i.letra}"): #W para wled, M pq si no lo es por ser una w al reves
            return 2
    if envia_certif("FIN_ADD", "OK:FIN_ADD"):
        return 3
    return 0
        
def setup(receptores):
    led = dio.DigitalInOut(board.LED)
    led.switch_to_output()
    led.value = True
    
    global uart
    #uart = UART(tX, rx, baudrate=115200, timeout = 0.2)#configuramos el puerto serie (rx,tx)
    
    try:
        recep_espn = [r for r in receptores if r.dir in ("wled", "ESPNow")]
        
        if not recep_espn:
            return 1
        if handshake():
            return 2
        if envia_macs(recep_espn):
            return 3
        return 0
    
    finally:
        led.value = False
        led.deinit()

trad = {"sil": 38, #igual que 37
            "playPau":37, #nasti de plasti en wled
            "sig":35,
            "ant":34,
            "volMen":32,
            "volMas":31,
            "onOff":30 
            }

def envia_certif(mensaje, respuesta, reint=3, espera=0.2):
    for _ in range(reint+1):
        env(mensaje)
        data = rec()
        if data == respuesta:
            return 0
        if data and data.startswith("ERR"):
            return 1
        sl(espera if _ < reint else 0)
        
    return 1
        

def envia_esp(letra, mens):
    global trad
    comando = trad.get(mens)
    if comando == None:
        return 1
    return envia_certif(f"CMD:{letra}:{comando}", f"OK:{letra}", espera = 0, reint = 1) * 2
    
"""
setup:
0: funciona bien
1: no hay receptores wled/ESPNow
2: no responde el esp (handshake)
3: error al registrar las MACs (CLR o ADD)

envia_esp:
0: enviado y confirmado por el esp
1: comando desconocido en trad()
2: el esp devolvió ERR o no contestó a tiempo
"""
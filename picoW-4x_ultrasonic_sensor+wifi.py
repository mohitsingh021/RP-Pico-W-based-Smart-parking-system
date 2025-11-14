import network
import socket
from machine import Pin
import utime

# Initialize WiFi on sender Pico W
ssid = "mohit\'s phone"
password = "mohitsingh"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(ssid, password)

while not wlan.isconnected():
    utime.sleep_ms(500)
print('Connected to WiFi', wlan.ifconfig())

# Define pins for sensors
sensors = [
    {'trig': Pin(15, Pin.OUT), 'echo': Pin(14, Pin.IN)},
    {'trig': Pin(17, Pin.OUT), 'echo': Pin(16, Pin.IN)},
#     {'trig': Pin(19, Pin.OUT), 'echo': Pin(18, Pin.IN)},
#     {'trig': Pin(21, Pin.OUT), 'echo': Pin(20, Pin.IN)}
]

def get_distance(trig, echo):
    trig.low()
    utime.sleep_us(2)
    trig.high()
    utime.sleep_us(10)
    trig.low()

    timeout = 30000
    start_time = utime.ticks_us()

    while echo.value() == 0:
        if utime.ticks_diff(utime.ticks_us(), start_time) > timeout:
            return None
        pulse_start = utime.ticks_us()

    start_high = utime.ticks_us()
    while echo.value() == 1:
        if utime.ticks_diff(utime.ticks_us(), start_high) > timeout:
            return None
        pulse_end = utime.ticks_us()

    pulse_duration = utime.ticks_diff(pulse_end, pulse_start)
    distance = (pulse_duration * 0.0343) / 2
    return distance

def check_sensors():
    presence = []
    for s in sensors:
        dist = get_distance(s['trig'], s['echo'])
        detected = (dist is not None and dist < 3)
        presence.append(detected)
    return presence

# UDP details
target_ip = '10.235.217.94'  # Replace with actual receiver Pico IP
target_port = 12345
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

while True:
    presence_list = check_sensors()
    msg = ''.join(['1' if p else '0' for p in presence_list])
    sock.sendto(msg.encode(), (target_ip, target_port))
    print('Sent:', msg)
    utime.sleep(1)

# Python loads this by itself when its folder is on PYTHONPATH. Any use of the network ends in an error, and is noted.
import socket, sys
def no(*_, **__):
    sys.stderr.write("NETWORK\n")
    raise OSError("no network in tests")
socket.socket.connect = no
socket.getaddrinfo = no

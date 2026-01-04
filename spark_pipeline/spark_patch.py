import socketserver

# Patch missing UnixStreamServer for Python 3.13 compatibility
if not hasattr(socketserver, "UnixStreamServer"):
    class UnixStreamServer:
        pass
    socketserver.UnixStreamServer = UnixStreamServer

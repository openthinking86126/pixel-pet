"""Exercise the same serial bridge as the app over an isolated pseudo-terminal."""
import os,pty,ctypes as c,threading,time
lib=c.CDLL('build/bridge.dylib')
a,b=pty.openpty()
fd=lib.pp_open(os.ttyname(b).encode())
assert fd>=0
def device():
    for i,cmd in enumerate([b'STATUS',b'DOCK',b'HOME'],1):
        s=b''
        while not s.endswith(b'\n'): s+=os.read(a,128)
        assert s==b'PP1 %d %s\n'%(i,cmd)
        os.write(a,b'PP1 0 OK PLAYING\nnoise\nPP')
        time.sleep(.01)
        os.write(a,b'1 %d OK %s\n'%(i,b'IDLE' if i==2 else b'EMPTY'))
thread=threading.Thread(target=device,daemon=True)
thread.start()
for cmd,status in [(b'STATUS',0),(b'DOCK',2),(b'HOME',0)]:
    assert lib.pp_call(fd,cmd)==status
assert lib.pp_call(fd,b'STATUS')==-1
thread.join(timeout=1)
assert not thread.is_alive()
lib.pp_close(fd)
assert lib.pp_call(-2,b'STATUS')==0
assert lib.pp_call(-2,b'DOCK')==1
assert lib.pp_call(-2,b'PLAY')==3
assert lib.pp_call(-2,b'NAP')==4
assert lib.pp_call(-2,b'WAKE')==2
assert lib.pp_call(-2,b'HOME')==0
print('PASS USB bridge, fragmented replies, unrelated IDs, timeout, preview')

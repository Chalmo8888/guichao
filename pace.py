"""Optional low-duty-cycle scheduling for short proofs on this workstation."""
import os,sys,time
def init():
    goal=int(os.getenv('FILM_REST_AT','0'))
    if not goal or os.name!='nt':return
    import ctypes as c
    nv=c.WinDLL('nvml.dll')
    gpu=c.c_void_p()
    if nv.nvmlInit_v2() or nv.nvmlDeviceGetHandleByIndex_v2(0,c.byref(gpu)):return
    def temp():
        t=c.c_uint()
        if nv.nvmlDeviceGetTemperature(gpu,0,c.byref(t)):return 0
        return t.value
    import atexit
    atexit.register(nv.nvmlShutdown)
    return temp,goal
guard=init()
def slot():
    if not guard:return
    temp,goal=guard
    while temp()>=goal:time.sleep(1.07)

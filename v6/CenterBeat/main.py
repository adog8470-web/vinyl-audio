import argparse,os,sys,logging,ctypes
from logging.handlers import RotatingFileHandler
from pathlib import Path
import tkinter as tk
from app import App,HOME,START,load_settings,save

def main():
    parser=argparse.ArgumentParser(description='Center Beat V6. Default = silent demo.')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--live',action='store_true')
    group.add_argument('--demo',action='store_true')
    group.add_argument('--list',action='store_true')
    group.add_argument('--outputs',nargs=2,type=int,metavar=('PC','HEADSET'))
    group.add_argument('--startup',choices=['on','off'])
    args=parser.parse_args()
    if args.list or args.outputs:
        from pycaw.pycaw import AudioUtilities
        devices=AudioUtilities.GetAllDevices(0,1)
        if args.list:
            for i,d in enumerate(devices):print(i,d.FriendlyName)
        else:
            if len(set(args.outputs))!=2 or min(args.outputs)<0 or max(args.outputs)>=len(devices):
                parser.error('Pick two different active output numbers from --list')
            cfg=load_settings();cfg['outputs']=[devices[i].id for i in args.outputs];save(cfg)
        return
    if args.startup:
        shortcut=START.with_suffix('.lnk')
        if args.startup=='off':
            shortcut.unlink(missing_ok=True)
            START.unlink(missing_ok=True)
            return
        import shutil,subprocess
        exe=Path(sys.executable).with_name('pythonw.exe')
        if not exe.exists():parser.error('pythonw.exe unavailable')
        dest=HOME/'Runtime'
        dest.mkdir(parents=True,exist_ok=True)
        for name in ('app.py','audio_input.py','center.py','links.py','main.py','launch.py'):
            source=Path(__file__).resolve().with_name(name)
            if source!=dest/name:shutil.copy2(source,dest/name)
        env=dict(os.environ,CB_EXE=str(exe),CB_LINK=str(shortcut),CB_DIR=str(dest))
        cmd="""$ErrorActionPreference='Stop'
$w=New-Object -ComObject WScript.Shell
$l=$w.CreateShortcut($env:CB_LINK)
$l.TargetPath=$env:CB_EXE
$l.WorkingDirectory=$env:CB_DIR
$l.Arguments='-B launch.py'
$l.Description='VinylAudio Center Beat live dashboard'
$l.Save()"""
        subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',cmd],env=env,check=True)
        if shortcut.exists() and START.exists():START.replace(HOME/'PreviousStartup.cmd.bak')
        return
    if args.live:
        if os.name!='nt':parser.error('Windows is required for live mode')
        HOME.mkdir(parents=True,exist_ok=True)
        logging.basicConfig(level=logging.WARNING,handlers=[RotatingFileHandler(HOME/'errors.log',maxBytes=350000,backupCount=2)])
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        kernel.CreateMutexW.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_wchar_p]
        kernel.CreateMutexW.restype=ctypes.c_void_p
        lock=kernel.CreateMutexW(None,0,'Local\\CenterBeatV6')
        if not lock:raise ctypes.WinError(ctypes.get_last_error())
        if ctypes.get_last_error()==183:return
    root=tk.Tk()
    app=App(root,args.live)
    root.mainloop()
if __name__=='__main__':main()

"""Start the local live dashboard, retrying failed launches only."""
import sys,time,logging,subprocess
from pathlib import Path
from logging.handlers import RotatingFileHandler
root=Path(__file__).resolve().parent
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s',handlers=[RotatingFileHandler(root.parent/'startup.log',maxBytes=200000,backupCount=2)])
for delay in (0,5,15,30,60):
    time.sleep(delay)
    try:
        logging.info('Starting Center Beat')
        result=subprocess.run([sys.executable,'-B',str(root/'main.py'),'--live'],cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        if result.returncode==0:
            logging.info('Dashboard closed normally')
            break
        logging.error('Exit %s %s',result.returncode,result.stderr[-3000:].decode(errors='replace'))
    except Exception:
        logging.exception('Launch failed')

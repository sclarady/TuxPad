import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import os
LOG_DIR = Path(os.environ.get('XDG_STATE_HOME', Path.home()/'.local/state')) / 'tuxpad/logs'
logger = logging.getLogger('tuxpad')
logger.setLevel(logging.INFO)
try:
    LOG_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    handler = RotatingFileHandler(LOG_DIR/'tuxpad.log', maxBytes=1024*1024, backupCount=3)
    handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'))
    logger.addHandler(handler)
except OSError:
    logger.addHandler(logging.NullHandler())

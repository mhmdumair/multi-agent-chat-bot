import logging
import os
from logging.handlers import RotatingFileHandler

# Ensure logs directory exists
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

# Create a custom logger
logger = logging.getLogger("telecom_simulator")
logger.setLevel(logging.DEBUG)

# Create handlers
# Rotating file handler (10 MB per file, max 5 files)
file_handler = RotatingFileHandler(
    os.path.join(LOG_DIR, "system.log"), 
    maxBytes=10*1024*1024, 
    backupCount=5
)
file_handler.setLevel(logging.DEBUG)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# Create formatters and add it to handlers
log_format = logging.Formatter('%(asctime)s - [%(levelname)s] - %(name)s - %(message)s')
file_handler.setFormatter(log_format)
console_handler.setFormatter(log_format)

# Add handlers to the logger
if not logger.handlers:
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

def get_logger(module_name):
    return logger.getChild(module_name)

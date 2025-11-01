import logging
import sys

def setup_logging():
    """
    Configures a logger to write all debug information and errors to a file.
    """
    # Define the log file that will be created
    LOG_FILENAME = "yaknew_debug.log"

    # Get the root logger
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)  # Set the lowest level to capture everything

    # Create a formatter to define the structure of log messages
    # This includes timestamp, log level, file name, line number, and the message
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)-8s - [%(filename)s:%(lineno)d] - %(message)s'
    )

    # Create a file handler to write logs to our file
    # mode='w' means the log file is overwritten each time the app starts
    file_handler = logging.FileHandler(LOG_FILENAME, mode='w', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)  # Log everything to the file
    file_handler.setFormatter(formatter)

    # Add the file handler to the root logger
    logger.addHandler(file_handler)

    # (Optional but good) Also log critical errors to the console
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(logging.ERROR) # Only log ERROR or higher to the console
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
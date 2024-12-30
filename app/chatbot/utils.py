import logging
import sys


# Setup logging
def setup_logging():
    """
    Set up logging for the application.

    Returns:
        A configured logger instance.
    """
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG)
    handler = logging.StreamHandler()
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter('%(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger

logger = setup_logging()

def graceful_shutdown(reason):
    """
    Perform a graceful shutdown of the application.

    Args:
        reason (str): The reason for shutting down the application.
    """
    logging.error(f"Shutting down the application: {reason}")
    sys.exit(1)
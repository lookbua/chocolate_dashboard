import logging
from pathlib import Path


def setup_logger():
    """Configure application logging to both a file and the console."""

    # Get project root (parent of utils)
    project_dir = Path(__file__).resolve().parent.parent

    # Create logs directory
    log_dir = project_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    # Define log file
    log_file = log_dir / "app.log"

    print(f"Log file location: {log_file}")

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )

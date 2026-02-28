import os
from dotenv import load_dotenv

load_dotenv(override=True)

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN", "")
ADOBE_STOCK_API_KEY = os.getenv("ADOBE_STOCK_API_KEY", "")
ADOBE_STOCK_ACCESS_TOKEN = os.getenv("ADOBE_STOCK_ACCESS_TOKEN", "")

GENERATED_IMAGES_DIR = os.getenv("GENERATED_IMAGES_DIR", "generated_images")
REVIEW_QUEUE_FILE = os.getenv("REVIEW_QUEUE_FILE", "review_queue/queue.json")

MAX_REGENERATION_ATTEMPTS = int(os.getenv("MAX_REGENERATION_ATTEMPTS", "3"))
DAILY_IMAGE_TARGET = int(os.getenv("DAILY_IMAGE_TARGET", "40"))

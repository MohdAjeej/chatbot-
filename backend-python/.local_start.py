import os

os.environ["DATABASE_PATH"] = r"C:\Users\azizp\Downloads\dental-chatbot-updated\chatbot-local-test.sqlite3"
os.environ["SITE_URLS"] = ""
os.environ["WP_SITE_URLS"] = ""

import uvicorn

uvicorn.run("app.main:app", host="127.0.0.1", port=3001)

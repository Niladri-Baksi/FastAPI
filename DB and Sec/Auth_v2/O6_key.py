#to generate secret keys...diff secret keys for each run
#Don't regenerate it every time you start FastAPI. Otherwise, previously issued JWT tokens will become invalid.

import secrets

SECRET_KEY=secrets.token_urlsafe(32)
print(SECRET_KEY)
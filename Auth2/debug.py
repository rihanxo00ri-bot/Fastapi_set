import logging
from enum import Enum

# configure logging once here
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("auth_app")

class AuthError(str, Enum):
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    INVALID_TOKEN = "INVALID_TOKEN"
    INVALID_PAYLOAD = "INVALID_PAYLOAD"


class UserRole(str, Enum):
    ADMIN = "admin"
    GUEST = "guest"
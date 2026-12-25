from dataclasses import dataclass

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request


@dataclass(frozen=True, slots=True)
class DemoUser:
    username: str
    outlet_id: str | None
    is_authenticated = True


class DemoAuthentication(BaseAuthentication):
    header = "X-Demo-User"
    users = {
        "uk": DemoUser(username="uk", outlet_id=None),
        "m01": DemoUser(username="m01", outlet_id="M01"),
    }

    def authenticate(self, request: Request) -> tuple[DemoUser, None]:
        username = request.headers.get(self.header, "")
        user = self.users.get(username)
        if user is None:
            raise AuthenticationFailed("Выберите тестового пользователя: uk или m01.")
        return user, None

    def authenticate_header(self, request: Request) -> str:
        return self.header

"""Gunicorn hooks. Keep password-reset tokens out of access logs."""
from gunicorn.glogging import Logger as BaseLogger

_RESET_TOKEN = "/accounts/password-reset/"


class AccessLogger(BaseLogger):
    def atoms(self, resp, req, environ, request_time):
        atoms = super().atoms(resp, req, environ, request_time)
        path = atoms.get("U") or ""
        parts = [part for part in path.split("/") if part]
        if path.startswith(_RESET_TOKEN) and len(parts) >= 4:
            atoms["U"] = "/accounts/password-reset/[redacted]"
            atoms["q"] = ""
            atoms["r"] = f"{atoms.get('m', '-')} {atoms['U']} {atoms.get('H', '-')}"
        return atoms


logger_class = "config.gunicorn.AccessLogger"

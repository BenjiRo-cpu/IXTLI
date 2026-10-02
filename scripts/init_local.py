"""Create local synthetic HMAC key once; never print or overwrite it."""
import secrets
from pathlib import Path

path=Path(__file__).resolve().parents[1]/'runtime/evidence-hmac.key'
path.parent.mkdir(exist_ok=True)
try:
    with path.open('xb') as stream:
        stream.write(secrets.token_bytes(32))
    path.chmod(0o600)
except FileExistsError:
    pass
print('Clave local preparada; valor no mostrado.')

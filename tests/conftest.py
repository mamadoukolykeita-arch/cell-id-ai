import os
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
import app as appmod

# Les tests ne doivent pas être bloqués par les limites de débit (état partagé en mémoire).
appmod.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False, RATELIMIT_ENABLED=False)
appmod.limiter.enabled = False

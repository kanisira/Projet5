import time
import requests

class GBIFClient:
    def __init__(self, base_url="https://api.gbif.org/v1", timeout=60, max_retries=6):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    def _get(self, url, params):
        # Retry avec backoff exponentiel en cas de 429/5xx
        for attempt in range(self.max_retries):
            r = requests.get(url, params=params, timeout=self.timeout)

            # OK
            if r.status_code == 200:
                return r

            # Rate limit / serveur instable
            if r.status_code in (429, 500, 502, 503, 504):
                retry_after = r.headers.get("Retry-After")
                if retry_after:
                    wait = float(retry_after)
                else:
                    wait = min(2 ** attempt, 60)  # 1,2,4,8,16,32,60s max

                print(f"⚠️ HTTP {r.status_code} → pause {wait:.0f}s puis retry ({attempt+1}/{self.max_retries})")
                time.sleep(wait)
                continue

            # Autre erreur => on stop
            r.raise_for_status()

        # Si on sort de la boucle, c’est qu’on a trop essayé
        raise requests.exceptions.HTTPError(f"Trop de retries (dernier status={r.status_code})", response=r)

    def search_species(self, limit=1000, offset=0):
        url = f"{self.base_url}/species/search"
        params = {"rank": "SPECIES", "status": "ACCEPTED", "limit": limit, "offset": offset}
        r = self._get(url, params)
        return r.json()

    def search_occurrences_with_images(self, taxon_key: int, limit=50, offset=0):
        url = f"{self.base_url}/occurrence/search"
        params = {"taxon_key": taxon_key, "media_type": "StillImage", "limit": limit, "offset": offset}
        r = self._get(url, params)
        return r.json()

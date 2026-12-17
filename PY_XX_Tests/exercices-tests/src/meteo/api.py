"""Une mini-API météo."""

import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from meteo.alertes import bulletin
from meteo.client import ClientFactice, ClientMeteo, VilleInconnue

app = FastAPI(title="Météo")


def get_client():
    if os.environ.get("METEO_FAKE") == "1":
        return ClientFactice()
    return ClientMeteo()


@app.get("/temperature/{ville}")
def temperature(ville: str, client=Depends(get_client)) -> dict:
    try:
        return {"ville": ville, "bulletin": bulletin(ville, client)}
    except VilleInconnue:
        raise HTTPException(404, f"ville inconnue : {ville}") from None


PAGE = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Météo</title></head>
<body>
  <h1>Météo</h1>
  <label for="ville">Ville</label> <input id="ville">
  <button id="afficher">Afficher</button>
  <p id="resultat" role="status"></p>
  <script>
    document.getElementById("afficher").addEventListener("click", async () => {
      const ville = document.getElementById("ville").value;
      const r = await fetch("/temperature/" + encodeURIComponent(ville));
      const corps = await r.json();
      document.getElementById("resultat").textContent = r.ok ? corps.bulletin : corps.detail;
    });
  </script>
</body></html>"""


@app.get("/", response_class=HTMLResponse)
def accueil() -> str:
    return PAGE

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from datetime import datetime
from threading import Lock


class LoggerMixin:
    _verrou = Lock()  # évite que les threads écrivent en même temps

    def log(self, message):
        ligne = f"[{datetime.now():%H:%M:%S}] {message}"
        with self._verrou:
            print(ligne)
            with open("log.txt", "a", encoding="utf-8") as f:
                f.write(ligne + "\n")


class ConnectionManager(LoggerMixin):
    def __init__(self, service_name):
        self.service_name = service_name

    def __enter__(self):
        self.log(f"Connexion à {self.service_name} établie.")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type:
            self.log(f"Erreur détectée : {exc_type.__name__} : {exc_value}")
        self.log(f"Déconnexion de {self.service_name}.")
        return False  # l'exception continue de remonter


def travailler(service):
    with ConnectionManager(service) as conn:
        conn.log(f"Tâche effectuée sur {conn.service_name}")


if __name__ == "__main__":
    # Partie 2 : fichier de log + connexion
    with ExitStack() as stack:
        log = stack.enter_context(open("log.txt", "a", encoding="utf-8"))
        conn = stack.enter_context(ConnectionManager("Serveur Web"))
        log.write(f"[{datetime.now():%H:%M:%S}] Tâche effectuée sur {conn.service_name}\n")

    # Partie 3 : simulation d'erreur
    try:
        with ExitStack() as stack:
            log = stack.enter_context(open("log.txt", "a", encoding="utf-8"))
            conn = stack.enter_context(ConnectionManager("Base de données"))
            raise RuntimeError("Erreur de traitement")
    except RuntimeError:
        print(f"Fichier log fermé : {log.closed}")

    # Extension : connexions en parallèle
    with ThreadPoolExecutor() as pool:
        list(pool.map(travailler, ["API  Météo", "API Paiement"]))
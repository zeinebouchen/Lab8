from contextlib import ExitStack, closing, contextmanager
from pathlib import Path
import sqlite3


# Partie 1 : __enter__ et __exit__
class TempFileWriter:
    def __init__(self, nom="temp.txt"):
        self.filepath = Path(nom)

    def __enter__(self):
        self.f = self.filepath.open("w", encoding="utf-8")
        print(f"[Ouverture] {self.filepath}")
        return self.f

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.f.close()
        self.filepath.unlink()
        print(f"[Fermeture] {self.filepath} supprimé")
        return False  # une exception éventuelle continue de remonter


# Partie 2 : contextmanager
@contextmanager
def temp_file(nom="temp.txt"):
    # on réutilise la classe : même comportement, écrit avec un générateur
    path = Path(nom)
    f = path.open("w", encoding="utf-8")
    print(f"[Ouverture] {path}")
    try:
        yield f
    finally:
        f.close()
        path.unlink()
        print(f"[Fermeture] {path} supprimé")


# Partie 3 : plusieurs ressources
@contextmanager
def fichier_journalise(nom):
    with open(nom, "w", encoding="utf-8") as f:
        print(f"[Ouverture] {nom}")
        try:
            yield f
        finally:
            print(f"[Fermeture] {nom}")


# Extension : reprise sur exception
@contextmanager
def ignorer_erreurs(*types):
    try:
        yield
    except types as e:
        print(f"Erreur ignorée : {e}")


# Extension : base de données
@contextmanager
def base_de_donnees(chemin=":memory:"):
    with closing(sqlite3.connect(chemin)) as connexion:
        print("[Ouverture] base")
        try:
            with connexion:  # commit si tout va bien, rollback sinon
                yield connexion
        finally:
            print("[Fermeture] base")


if __name__ == "__main__":
    with TempFileWriter("brouillon.txt") as f:
        f.write("Contenu temporaire\n")

    with temp_file() as f:
        f.write("Autre test\n")

    with ExitStack() as stack:
        files = [stack.enter_context(fichier_journalise(p))
                 for p in ["note.txt", "cours.txt", "exercice.txt"]]
        for f in files:
            f.write("test\n")

    with ignorer_erreurs(ValueError):
        with temp_file() as f:
            raise ValueError("problème de test")

    with base_de_donnees() as db:
        db.execute("CREATE TABLE taches (titre TEXT)")
        db.execute("INSERT INTO taches VALUES (?)", ("Test",))
        print(db.execute("SELECT titre FROM taches").fetchone())
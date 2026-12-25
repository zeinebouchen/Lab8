import csv
from contextlib import ExitStack
from datetime import datetime


class BatchProcessor:
    def __init__(self, chemin_csv, chemin_journal="historique.log"):
        self.chemin_csv = chemin_csv
        self.chemin_journal = chemin_journal

    def __enter__(self):
        # si une ouverture échoue, ExitStack ferme ce qui est déjà ouvert
        with ExitStack() as pile:
            self.journal = pile.enter_context(
                open(self.chemin_journal, "a", encoding="utf-8"))
            try:
                self.fichier = pile.enter_context(
                    open(self.chemin_csv, newline="", encoding="utf-8"))
            except OSError as e:
                self.log(f"Ouverture impossible : {e}")
                raise
            self.log(f"Début du traitement de {self.chemin_csv}")
            # tout est ouvert : la fermeture est confiée à __exit__
            self.pile = pile.pop_all()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            if exc_type:
                self.log(f"Arrêt sur erreur : {exc_type.__name__} : {exc_value}")
            self.log("Fin du traitement")
        finally:
            self.pile.close()  # ferme les deux fichiers
        return False

    def log(self, message):
        try:
            self.journal.write(f"[{datetime.now():%d/%m/%Y %H:%M:%S}] {message}\n")
            self.journal.flush()
        except OSError as e:
            print(f"Écriture du journal impossible : {e}")
            raise

    def traiter(self):
        try:
            for numero, ligne in enumerate(csv.reader(self.fichier), start=1):
                if not ligne:
                    continue
                try:
                    resultat = self.executer(ligne)
                except ValueError as e:
                    # une mauvaise ligne n'arrête pas les suivantes
                    self.log(f"Ligne {numero} ignorée : {e}")
                    print(f"Ligne {numero} : erreur")
                else:
                    self.log(f"Ligne {numero} traitée : {resultat}")
                    print(f"Ligne {numero} : {resultat}")
        except (csv.Error, UnicodeDecodeError, OSError) as e:
            self.log(f"Erreur de lecture : {e}")
            raise

    def executer(self, ligne):
        operation, valeur = ligne  # ValueError s'il n'y a pas 2 colonnes
        if operation == "majuscule":
            return valeur.upper()
        if operation == "carre":
            return int(valeur) ** 2
        if operation == "inverser":
            return valeur[::-1]
        raise ValueError(f"opération inconnue : {operation}")


if __name__ == "__main__":
    # crée un CSV d'exemple, sans écraser un fichier existant
    try:
        with open("operations.csv", "x", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([
                ["majuscule", "zeineb"],
                ["carre", "4"],
                ["carre", "abc"],
                ["inverser", "ouchen"],
            ])
    except FileExistsError:
        pass

    try:
        with BatchProcessor("operations.csv") as batch:
            batch.traiter()
    except (OSError, csv.Error, UnicodeDecodeError) as e:
        print(f"Traitement interrompu : {e}")
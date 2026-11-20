import json
from pathlib import Path


class JsonObjectWriter:
    """Écrit un objet JSON clé par clé, sans tout garder en mémoire."""

    def __init__(self, chemin, indent=2):
        self.chemin = Path(chemin)
        self.indent = indent
        self._fichier = None
        self._premier = True

    def __enter__(self):
        self._fichier = self.chemin.open("w", encoding="utf-8")
        self._fichier.write("{")
        return self
    def write_item(self, cle, valeur):
        separateur = "\n" if self._premier else ",\n"
        cle_json = json.dumps(str(cle), ensure_ascii=False)
        valeur_json = json.dumps(valeur, ensure_ascii=False, indent=self.indent)
        valeur_json = valeur_json.replace("\n", "\n" + " " * self.indent)
        self._fichier.write(f"{separateur}{' ' * self.indent}{cle_json}: {valeur_json}")
        self._premier = False

    def write(self, dico):
        """Écrit toutes les paires clé/valeur d'un dict (ex. un dict de dicts)."""
        for cle, valeur in dico.items():
            self.write_item(cle, valeur)

    def write(self, cle, valeur):
        separateur = "\n" if self._premier else ",\n"
        cle_json = json.dumps(str(cle), ensure_ascii=False)
        valeur_json = json.dumps(valeur, ensure_ascii=False, indent=self.indent)
        # Indente la valeur pour qu'elle s'aligne sous sa clé
        valeur_json = valeur_json.replace("\n", "\n" + " " * self.indent)
        self._fichier.write(f"{separateur}{' ' * self.indent}{cle_json}: {valeur_json}")
        self._premier = False

    def __exit__(self, *exc):
        self._fichier.write("\n}\n" if not self._premier else "}\n")
        self._fichier.close()

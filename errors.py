class ErreurLexicale(Exception):
    #Caractère ou token non reconnu
    def __init__(self, message, ligne=None):
        self.ligne = ligne
        if ligne:
            super().__init__(f"[Erreur Lexicale - ligne {ligne}] {message}")
        else:
            super().__init__(f"[Erreur Lexicale] {message}")

class ErreurSyntaxique(Exception):
    #Structure du code incorrecte
    def __init__(self, message, ligne=None):
        self.ligne = ligne
        if ligne:
            super().__init__(f"[Erreur Syntaxique - ligne {ligne}] {message}")
        else:
            super().__init__(f"[Erreur Syntaxique] {message}")

class ErreurSemantique(Exception):
    #Problème de sens : variable non définie, division par 0..
    def __init__(self, message):
        super().__init__(f"[Erreur Sémantique] {message}")
import re
from errors import ErreurLexicale
class Token:
    def __init__(self, type_, valeur, ligne):
        self.type = type_
        self.valeur = valeur
        self.ligne = ligne
    def __repr__(self):
        return f"Token({self.type}, {self.valeur}, ligne={self.ligne})"

MOTS_CLES = {
    "si": "SI",
    "alors": "ALORS",
    "afficher": "AFFICHER",
    "repeter": "REPETER"
}

TOKENS_REGLES = [
    ('COMMENTAIRE_MULTI', re.compile(r'/\*.*?\*/', re.DOTALL)),
    ('COMMENTAIRE',      re.compile(r'#.*')),
    ('NOMBRE',           re.compile(r'\d+(\.\d+)?')),
    ('TEXTE',            re.compile(r'"[^"]*"')),
    ('VARIABLE',         re.compile(r'[a-zA-Z_][a-zA-Z0-9_]*')),
    ('EGAL',             re.compile(r'==')),
    ('AFFECTE',          re.compile(r'=')),
    ('PLUS',             re.compile(r'\+')),
    ('MOINS',            re.compile(r'-')),
    ('FOIS',             re.compile(r'\*')),
    ('DIVISE',           re.compile(r'/')),
    ('SUP',              re.compile(r'>')),
    ('INF',              re.compile(r'<')),
    ('LPAREN',           re.compile(r'\(')),
    ('RPAREN',           re.compile(r'\)')),
    ('LBRACE',           re.compile(r'\{')),
    ('RBRACE',           re.compile(r'\}')),
    ('NEWLINE',          re.compile(r'\n')),
    ('ESPACE',           re.compile(r'[ \t]+')),
]

def tokeniser(code):
    tokens = []
    ligne = 1
    position = 0

    while position < len(code):
        for type_token, regex in TOKENS_REGLES:
            match = regex.match(code, position)
            if match:
                valeur = match.group(0)
                if type_token == 'NEWLINE':
                    ligne += 1
                elif type_token not in ('ESPACE', 'COMMENTAIRE', 'COMMENTAIRE_MULTI'):
                    if type_token == "VARIABLE":
                        type_token = MOTS_CLES.get(valeur, "VARIABLE")
                    tokens.append(Token(type_token, valeur, ligne))
                if type_token == 'COMMENTAIRE_MULTI':
                    ligne += valeur.count('\n')
                position = match.end()
                break
        else:
            raise ErreurLexicale(
                f"Caractère non reconnu : '{code[position]}' à la position {position}",
                ligne
            )

    tokens.append(Token('FIN', '', ligne))
    return tokens


# ---- TEST ----
if __name__ == "__main__":
    code = '''
# Ceci est un commentaire sur une ligne
x = 10

/* Ceci est un commentaire
   sur plusieurs lignes */
y = 5

si x > y alors {
    afficher("x est plus grand")
}
'''

    print("=== TOKENS PRODUITS ===")
    for tok in tokeniser(code):
        print(tok)
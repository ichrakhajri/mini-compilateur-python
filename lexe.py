# -*- coding: utf-8 -*-
# lexe.py
import re
from errors import ErreurLexicale


class Token:
    def __init__(self, type_, valeur, ligne):
        self.type   = type_
        self.valeur = valeur
        self.ligne  = ligne

    def __repr__(self):
        return "Token(" + self.type + ", " + str(self.valeur) + ", ligne=" + str(self.ligne) + ")"


# -- Mots-cles --
MOTS_CLES = {
    "si":       "SI",
    "alors":    "ALORS",
    "sinon":    "SINON",
    "afficher": "AFFICHER",
    "repeter":  "REPETER",
    "tant":     "TANT",
    "que":      "QUE",
    "pour":     "POUR",      # NOUVEAU
    "de":       "DE",        # NOUVEAU
    "a":        "A",         # NOUVEAU
    "et":       "ET",        # NOUVEAU
    "ou":       "OU",        # NOUVEAU
    "fonction": "FONCTION",
    "longueur": "LONGUEUR",  # NOUVEAU
}

# -- Regles lexicales (ordre important) --
TOKENS_REGLES = [
    ('COMMENTAIRE_MULTI', re.compile(r'/\*.*?\*/', re.DOTALL)),
    ('COMMENTAIRE',       re.compile(r'#.*')),
    ('NOMBRE',            re.compile(r'\d+(\.\d+)?')),
    ('TEXTE',             re.compile(r'"[^"]*"')),
    ('VARIABLE',          re.compile(r'[a-zA-Z_][a-zA-Z0-9_]*')),
    # operateurs doubles EN PREMIER
    ('SUPEGAL',           re.compile(r'>=')),
    ('INFEGAL',           re.compile(r'<=')),
    ('EGAL',              re.compile(r'==')),
    ('DIFFERENT',         re.compile(r'!=')),
    # operateurs simples
    ('AFFECTE',           re.compile(r'=')),
    ('PLUS',              re.compile(r'\+')),
    ('MOINS',             re.compile(r'-')),
    ('FOIS',              re.compile(r'\*')),
    ('DIVISE',            re.compile(r'/')),
    ('SUP',               re.compile(r'>')),
    ('INF',               re.compile(r'<')),
    # delimiteurs
    ('LPAREN',            re.compile(r'\(')),
    ('RPAREN',            re.compile(r'\)')),
    ('LBRACE',            re.compile(r'\{')),
    ('RBRACE',            re.compile(r'\}')),
    ('LBRACKET',          re.compile(r'\[')),
    ('RBRACKET',          re.compile(r'\]')),
    ('VIRGULE',           re.compile(r',')),
    # espaces
    ('NEWLINE',           re.compile(r'\n')),
    ('ESPACE',            re.compile(r'[ \t]+')),
]


def tokeniser(code):
    tokens   = []
    ligne    = 1
    position = 0

    while position < len(code):
        for type_token, regex in TOKENS_REGLES:
            match = regex.match(code, position)
            if match:
                valeur = match.group(0)
                if type_token == 'NEWLINE':
                    ligne += 1
                elif type_token == 'COMMENTAIRE_MULTI':
                    ligne += valeur.count('\n')
                elif type_token not in ('ESPACE', 'COMMENTAIRE'):
                    if type_token == 'VARIABLE':
                        type_token = MOTS_CLES.get(valeur, 'VARIABLE')
                    tokens.append(Token(type_token, valeur, ligne))
                position = match.end()
                break
        else:
            raise ErreurLexicale(
                "Caractere non reconnu : '" + code[position] + "' a la position " + str(position),
                ligne
            )

    tokens.append(Token('FIN', '', ligne))
    return tokens

# ── TEST ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    code = '''
# commentaire simple
x = 10

/* commentaire
   multi-ligne */
y = 5

si x > y alors {
    afficher("x est plus grand")
}

tant que x > 0 {
    x = x - 1
}

fonction saluer(nom) {
    afficher(nom)
}
'''
    print("=== TOKENS PRODUITS ===")
    for tok in tokeniser(code):
        print(tok)
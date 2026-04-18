from ast_nodes import *
from errors import ErreurSyntaxique
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
    def token_actuel(self):
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return self.tokens[-1]  # sécurité
    def avancer(self):
        tok = self.token_actuel()
        self.position += 1
        return tok
    def consommer(self, type_attendu):
        tok = self.token_actuel()
        if tok.type != type_attendu:
            raise ErreurSyntaxique(
                f"Attendu '{type_attendu}', trouvé '{tok.type}' ('{tok.valeur}')",
                tok.ligne
            )
        return self.avancer()

    def ignorer_newlines(self):
        while self.token_actuel().type == 'NEWLINE':
            self.avancer()

    def expression(self):
        gauche = self.terme()
        while self.token_actuel().type in ('PLUS', 'MOINS'):
            op = self.avancer().valeur
            droite = self.terme()
            gauche = OperationBinaire(gauche, op, droite)
        return gauche

    def terme(self):
        gauche = self.facteur()
        while self.token_actuel().type in ('FOIS', 'DIVISE'):
            op = self.avancer().valeur
            droite = self.facteur()
            gauche = OperationBinaire(gauche, op, droite)
        return gauche

    def facteur(self):
        tok = self.token_actuel()

        if tok.type == 'NOMBRE':
            self.avancer()
            valeur = float(tok.valeur) if '.' in tok.valeur else int(tok.valeur)
            return Nombre(valeur)

        elif tok.type == 'TEXTE':
            self.avancer()
            return Texte(tok.valeur[1:-1])

        elif tok.type == 'VARIABLE':
            self.avancer()
            return Variable(tok.valeur)

        elif tok.type == 'LPAREN':
            self.avancer()
            expr = self.expression()
            self.consommer('RPAREN')
            return expr

        else:
            raise ErreurSyntaxique(
                f"Expression invalide près de '{tok.valeur}'",
                tok.ligne
            )

    def condition(self):
        gauche = self.expression()
        tok = self.token_actuel()

        if tok.type in ('SUP', 'INF', 'EGAL'):
            op = self.avancer().valeur
            droite = self.expression()
            return OperationBinaire(gauche, op, droite)

        raise ErreurSyntaxique(
            f"Opérateur de comparaison attendu près de '{tok.valeur}'",
            tok.ligne
        )

    def instruction(self):
        self.ignorer_newlines()
        tok = self.token_actuel()
        if tok.type == 'AFFICHER':
            self.avancer()
            self.consommer('LPAREN')
            expr = self.expression()
            self.consommer('RPAREN')
            return Afficher(expr)
        elif tok.type == 'SI':
            self.avancer()
            cond = self.condition()
            self.consommer('ALORS')
            self.consommer('LBRACE')
            corps = self.bloc()
            self.consommer('RBRACE')
            return Si(cond, corps)
        elif tok.type == 'REPETER':
            self.avancer()
            nb = self.expression()  
            self.consommer('LBRACE')
            corps = self.bloc()
            self.consommer('RBRACE')
            return Repeter(nb, corps)
        elif tok.type == 'VARIABLE':
            nom = tok.valeur
            self.avancer()
            self.consommer('AFFECTE')
            expr = self.expression()
            return Affectation(nom, expr)

        else:
            raise ErreurSyntaxique(
                f"Instruction invalide près de '{tok.valeur}'",
                tok.ligne
            )

    def bloc(self):
        instructions = []
        self.ignorer_newlines()

        while self.token_actuel().type not in ('RBRACE', 'FIN'):
            instructions.append(self.instruction())
            self.ignorer_newlines()

        return instructions

    def analyser(self):
        instructions = []
        self.ignorer_newlines()

        while self.token_actuel().type != 'FIN':
            instructions.append(self.instruction())
            self.ignorer_newlines()

        return Programme(instructions)


# ---- TEST ----
if __name__ == "__main__":
    from lexe import tokeniser

    code = '''
# test
x = 10
y = 5

repeter 2 + 1 {
    afficher(x + y)
}
'''

    tokens = tokeniser(code)
    parser = Parser(tokens)
    arbre = parser.analyser()

    print("AST construit avec succès !")
    for instr in arbre.instructions:
        print("→", type(instr).__name__)
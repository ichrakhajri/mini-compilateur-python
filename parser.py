# -*- coding: utf-8 -*-
# parser.py
from ast_nodes import *
from errors import ErreurSyntaxique


class Parser:
    def __init__(self, tokens):
        self.tokens   = tokens
        self.position = 0

    # -- Navigation --

    def token_actuel(self):
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return self.tokens[-1]

    def avancer(self):
        tok = self.token_actuel()
        self.position += 1
        return tok

    def consommer(self, type_attendu):
        tok = self.token_actuel()
        if tok.type != type_attendu:
            raise ErreurSyntaxique(
                "Attendu '" + type_attendu + "', trouve '" + tok.type + "' ('" + tok.valeur + "')",
                tok.ligne
            )
        return self.avancer()

    def ignorer_newlines(self):
        while self.token_actuel().type == 'NEWLINE':
            self.avancer()

    # -- Expressions --

    def expression(self):
        gauche = self.terme()
        while self.token_actuel().type in ('PLUS', 'MOINS'):
            op     = self.avancer().valeur
            droite = self.terme()
            gauche = OperationBinaire(gauche, op, droite)
        return gauche

    def terme(self):
        gauche = self.facteur()
        while self.token_actuel().type in ('FOIS', 'DIVISE'):
            op     = self.avancer().valeur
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

        elif tok.type == 'LBRACKET':
            return self._liste()

        # NOUVEAU : longueur(liste)
        elif tok.type == 'LONGUEUR':
            self.avancer()
            self.consommer('LPAREN')
            arg = self.expression()
            self.consommer('RPAREN')
            return AppelFonction('__longueur__', [arg])

        elif tok.type == 'VARIABLE':
            nom = tok.valeur
            self.avancer()
            if self.token_actuel().type == 'LPAREN':
                return self._appel_fonction(nom)
            if self.token_actuel().type == 'LBRACKET':
                self.avancer()
                index = self.expression()
                self.consommer('RBRACKET')
                return AccesListe(nom, index)
            return Variable(nom)

        elif tok.type == 'LPAREN':
            self.avancer()
            expr = self.expression()
            self.consommer('RPAREN')
            return expr

        else:
            raise ErreurSyntaxique(
                "Expression invalide pres de '" + tok.valeur + "'",
                tok.ligne
            )

    # -- Listes --

    def _liste(self):
        self.consommer('LBRACKET')
        elements = []
        while self.token_actuel().type != 'RBRACKET':
            elements.append(self.expression())
            if self.token_actuel().type == 'VIRGULE':
                self.avancer()
        self.consommer('RBRACKET')
        return Liste(elements)

    # -- Appel de fonction --

    def _appel_fonction(self, nom):
        self.consommer('LPAREN')
        args = []
        while self.token_actuel().type != 'RPAREN':
            args.append(self.expression())
            if self.token_actuel().type == 'VIRGULE':
                self.avancer()
        self.consommer('RPAREN')
        return AppelFonction(nom, args)

    # -- Conditions avec et / ou -- MODIFIE
    def condition(self):
        gauche = self._condition_simple()
        # gere : condition et condition  /  condition ou condition
        while self.token_actuel().type in ('ET', 'OU'):
            op     = self.avancer().valeur   # 'et' ou 'ou'
            droite = self._condition_simple()
            gauche = OperationLogique(gauche, op, droite)
        return gauche

    def _condition_simple(self):
        gauche = self.expression()
        tok    = self.token_actuel()
        if tok.type in ('SUP', 'INF', 'EGAL', 'SUPEGAL', 'INFEGAL', 'DIFFERENT'):
            op     = self.avancer().valeur
            droite = self.expression()
            return OperationBinaire(gauche, op, droite)
        raise ErreurSyntaxique(
            "Operateur de comparaison attendu pres de '" + tok.valeur + "'",
            tok.ligne
        )

    # -- Instructions --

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
            return self._si()

        elif tok.type == 'REPETER':
            self.avancer()
            nb = self.expression()
            self.consommer('LBRACE')
            corps = self.bloc()
            self.consommer('RBRACE')
            return Repeter(nb, corps)

        elif tok.type == 'TANT':
            return self._tant_que()

        elif tok.type == 'POUR':        # NOUVEAU
            return self._pour()

        elif tok.type == 'FONCTION':
            return self._declaration_fonction()

        elif tok.type == 'VARIABLE':
            nom = tok.valeur
            self.avancer()
            if self.token_actuel().type == 'LPAREN':
                return self._appel_fonction(nom)
            self.consommer('AFFECTE')
            expr = self.expression()
            return Affectation(nom, expr)

        else:
            raise ErreurSyntaxique(
                "Instruction invalide pres de '" + tok.valeur + "'",
                tok.ligne
            )

    # -- Si / Sinon --

    def _si(self):
        self.avancer()
        cond = self.condition()
        self.consommer('ALORS')
        self.consommer('LBRACE')
        corps_si = self.bloc()
        self.consommer('RBRACE')
        corps_sinon = None
        self.ignorer_newlines()
        if self.token_actuel().type == 'SINON':
            self.avancer()
            self.consommer('LBRACE')
            corps_sinon = self.bloc()
            self.consommer('RBRACE')
        return Si(cond, corps_si, corps_sinon)

    # -- Tant que --

    def _tant_que(self):
        self.avancer()
        self.consommer('QUE')
        cond = self.condition()
        self.consommer('LBRACE')
        corps = self.bloc()
        self.consommer('RBRACE')
        return TantQue(cond, corps)

    # -- Pour -- NOUVEAU
    # syntaxe : pour i de 1 a 10 { ... }

    def _pour(self):
        self.avancer()                          # consomme 'pour'
        variable = self.consommer('VARIABLE').valeur
        self.consommer('DE')                    # consomme 'de'
        debut = self.expression()
        self.consommer('A')                     # consomme 'a'
        fin   = self.expression()
        self.consommer('LBRACE')
        corps = self.bloc()
        self.consommer('RBRACE')
        return Pour(variable, debut, fin, corps)

    # -- Declaration de fonction --

    def _declaration_fonction(self):
        self.avancer()
        nom = self.consommer('VARIABLE').valeur
        self.consommer('LPAREN')
        params = []
        while self.token_actuel().type != 'RPAREN':
            params.append(self.consommer('VARIABLE').valeur)
            if self.token_actuel().type == 'VIRGULE':
                self.avancer()
        self.consommer('RPAREN')
        self.consommer('LBRACE')
        corps = self.bloc()
        self.consommer('RBRACE')
        return DeclarationFonction(nom, params, corps)

    # -- Blocs --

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


# ── TEST ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from lexe import tokeniser

    code = '''
x = 10
y = 3

si x > y alors {
    afficher("x est grand")
} sinon {
    afficher("y est grand")
}

repeter 2 {
    afficher(x + y)
}

tant que y > 0 {
    y = y - 1
}
afficher(y)

fonction double(n) {
    afficher(n * 2)
}
double(5)
'''
    tokens = tokeniser(code)
    arbre  = Parser(tokens).analyser()
    print("AST construit avec succès !")
    for instr in arbre.instructions:
        print("→", type(instr).__name__)
from ast_nodes import *
from errors import ErreurSemantique

class Interpreteur:
    def __init__(self):
        self.variables = {}

    def evaluer(self, noeud):

        if isinstance(noeud, Nombre):
            return noeud.valeur

        elif isinstance(noeud, Texte):
            return noeud.valeur

        elif isinstance(noeud, Variable):
            if noeud.nom not in self.variables:
                raise ErreurSemantique(
                    f"Variable '{noeud.nom}' non définie"
                )
            return self.variables[noeud.nom]

        elif isinstance(noeud, OperationBinaire):
            g = self.evaluer(noeud.gauche)
            d = self.evaluer(noeud.droite)
            if noeud.operateur == '+':
                # concaténation texte + texte
                return str(g) + str(d) if isinstance(g, str) or isinstance(d, str) else g + d
            if noeud.operateur == '-': return g - d
            if noeud.operateur == '*': return g * d
            if noeud.operateur == '/':
                if d == 0:
                    raise ErreurSemantique("Division par zéro !")
                return g / d
            if noeud.operateur == '>':  return g > d
            if noeud.operateur == '<':  return g < d
            if noeud.operateur == '==': return g == d

        elif isinstance(noeud, Affectation):
            valeur = self.evaluer(noeud.expression)
            self.variables[noeud.nom] = valeur

        elif isinstance(noeud, Afficher):
            valeur = self.evaluer(noeud.expression)
            # Affiche proprement : entier sans .0
            if isinstance(valeur, float) and valeur.is_integer():
                print(int(valeur))
            else:
                print(valeur)

        elif isinstance(noeud, Si):
            if self.evaluer(noeud.condition):
                for instr in noeud.corps:
                    self.evaluer(instr)

        elif isinstance(noeud, Repeter):
            nb = noeud.nombre
            if isinstance(nb, Nombre):
                nb = int(nb.valeur)
            else:
                nb = int(nb)
            for _ in range(nb):
                for instr in noeud.corps:
                    self.evaluer(instr)
        elif isinstance(noeud, Programme):
            for instr in noeud.instructions:
                self.evaluer(instr)
# -*- coding: utf-8 -*-
# interpreter.py
from ast_nodes import *
from errors import ErreurSemantique


class Interpreteur:
    def __init__(self):
        self.variables = {}
        self.fonctions = {}

    def evaluer(self, noeud):

        # -- Valeurs litterales --
        if isinstance(noeud, Nombre):
            return noeud.valeur

        if isinstance(noeud, Texte):
            return noeud.valeur

        # -- Variable --
        if isinstance(noeud, Variable):
            if noeud.nom not in self.variables:
                raise ErreurSemantique("Variable '" + noeud.nom + "' non definie")
            return self.variables[noeud.nom]

        # -- Operations binaires --
        if isinstance(noeud, OperationBinaire):
            g  = self.evaluer(noeud.gauche)
            d  = self.evaluer(noeud.droite)
            op = noeud.operateur
            if op == '+':
                if isinstance(g, str) or isinstance(d, str):
                    return str(g) + str(d)
                return g + d
            if op == '-':  return g - d
            if op == '*':  return g * d
            if op == '/':
                if d == 0:
                    raise ErreurSemantique("Division par zero !")
                return g / d
            if op == '>':  return g > d
            if op == '<':  return g < d
            if op == '==': return g == d
            if op == '>=': return g >= d
            if op == '<=': return g <= d
            if op == '!=': return g != d

        # -- Operations logiques : et / ou -- NOUVEAU
        if isinstance(noeud, OperationLogique):
            g  = self.evaluer(noeud.gauche)
            op = noeud.operateur
            # evaluation paresseuse : inutile d'evaluer droite si resultat connu
            if op == 'et':
                if not g:
                    return False
                return bool(self.evaluer(noeud.droite))
            if op == 'ou':
                if g:
                    return True
                return bool(self.evaluer(noeud.droite))

        # -- Affectation --
        if isinstance(noeud, Affectation):
            self.variables[noeud.nom] = self.evaluer(noeud.expression)
            return None

        # -- Afficher --
        if isinstance(noeud, Afficher):
            val = self.evaluer(noeud.expression)
            if isinstance(val, float) and val.is_integer():
                print(int(val))
            elif isinstance(val, list):
                print(val)
            else:
                print(val)
            return None

        # -- Si / Sinon --
        if isinstance(noeud, Si):
            if self.evaluer(noeud.condition):
                for i in noeud.corps_si:
                    self.evaluer(i)
            elif noeud.corps_sinon:
                for i in noeud.corps_sinon:
                    self.evaluer(i)
            return None

        # -- Repeter --
        if isinstance(noeud, Repeter):
            nb = self.evaluer(noeud.nombre)
            if not isinstance(nb, (int, float)):
                raise ErreurSemantique("Le nombre de repetitions doit etre un nombre")
            for _ in range(int(nb)):
                for i in noeud.corps:
                    self.evaluer(i)
            return None

        # -- Tant que --
        if isinstance(noeud, TantQue):
            compteur = 0
            while self.evaluer(noeud.condition):
                for i in noeud.corps:
                    self.evaluer(i)
                compteur += 1
                if compteur > 10000:
                    raise ErreurSemantique("Boucle infinie detectee (plus de 10000 iterations)")
            return None

        # -- Pour -- NOUVEAU
        # pour i de 1 a 5 => i prend les valeurs 1, 2, 3, 4, 5
        if isinstance(noeud, Pour):
            debut = self.evaluer(noeud.debut)
            fin   = self.evaluer(noeud.fin)
            if not isinstance(debut, (int, float)) or not isinstance(fin, (int, float)):
                raise ErreurSemantique("Les bornes de 'pour' doivent etre des nombres")
            for valeur in range(int(debut), int(fin) + 1):
                self.variables[noeud.variable] = valeur
                for i in noeud.corps:
                    self.evaluer(i)
            return None

        # -- Declaration de fonction --
        if isinstance(noeud, DeclarationFonction):
            self.fonctions[noeud.nom] = noeud
            return None

        # -- Appel de fonction --
        if isinstance(noeud, AppelFonction):

            # Fonction native : longueur(liste) -- NOUVEAU
            if noeud.nom == '__longueur__':
                val = self.evaluer(noeud.arguments[0])
                if isinstance(val, list):
                    return len(val)
                if isinstance(val, str):
                    return len(val)
                raise ErreurSemantique("longueur() attend une liste ou un texte")

            if noeud.nom not in self.fonctions:
                raise ErreurSemantique("Fonction '" + noeud.nom + "' non definie")
            fn   = self.fonctions[noeud.nom]
            args = [self.evaluer(a) for a in noeud.arguments]
            if len(args) != len(fn.params):
                raise ErreurSemantique(
                    "'" + noeud.nom + "' attend " + str(len(fn.params)) +
                    " argument(s), recu " + str(len(args))
                )
            anciens = dict(self.variables)
            for param, val in zip(fn.params, args):
                self.variables[param] = val
            for i in fn.corps:
                self.evaluer(i)
            self.variables = anciens
            return None

        # -- Listes --
        if isinstance(noeud, Liste):
            return [self.evaluer(e) for e in noeud.elements]

        if isinstance(noeud, AccesListe):
            if noeud.nom not in self.variables:
                raise ErreurSemantique("Variable '" + noeud.nom + "' non definie")
            lst = self.variables[noeud.nom]
            idx = self.evaluer(noeud.index)
            if not isinstance(lst, list):
                raise ErreurSemantique("'" + noeud.nom + "' n'est pas une liste")
            idx = int(idx)
            if idx < 0 or idx >= len(lst):
                raise ErreurSemantique("Index " + str(idx) + " hors limites (taille : " + str(len(lst)) + ")")
            return lst[idx]

        # -- Programme --
        if isinstance(noeud, Programme):
            for i in noeud.instructions:
                self.evaluer(i)
            return None
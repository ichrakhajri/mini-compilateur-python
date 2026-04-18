# ast_nodes.py

# -- Valeurs de base --
class Nombre:
    def __init__(self, valeur): self.valeur = valeur

class Texte:
    def __init__(self, valeur): self.valeur = valeur

class Variable:
    def __init__(self, nom): self.nom = nom

class Affectation:
    def __init__(self, nom, expression):
        self.nom = nom
        self.expression = expression

class OperationBinaire:
    def __init__(self, gauche, operateur, droite):
        self.gauche    = gauche
        self.operateur = operateur
        self.droite    = droite

# NOUVEAU : et / ou logiques
class OperationLogique:
    def __init__(self, gauche, operateur, droite):
        self.gauche    = gauche
        self.operateur = operateur   # 'et' ou 'ou'
        self.droite    = droite

class Afficher:
    def __init__(self, expression): self.expression = expression

# -- Si / Sinon --
class Si:
    def __init__(self, condition, corps_si, corps_sinon=None):
        self.condition   = condition
        self.corps_si    = corps_si
        self.corps_sinon = corps_sinon

# -- Boucle repeter --
class Repeter:
    def __init__(self, nombre, corps):
        self.nombre = nombre
        self.corps  = corps

# -- Boucle tant que --
class TantQue:
    def __init__(self, condition, corps):
        self.condition = condition
        self.corps     = corps

# -- Boucle pour -- NOUVEAU
class Pour:
    def __init__(self, variable, debut, fin, corps):
        self.variable = variable   # nom de la variable ex: "i"
        self.debut    = debut      # expression de depart
        self.fin      = fin        # expression de fin
        self.corps    = corps

# -- Fonctions --
class DeclarationFonction:
    def __init__(self, nom, params, corps):
        self.nom    = nom
        self.params = params
        self.corps  = corps

class AppelFonction:
    def __init__(self, nom, arguments):
        self.nom       = nom
        self.arguments = arguments

# -- Listes --
class Liste:
    def __init__(self, elements): self.elements = elements

class AccesListe:
    def __init__(self, nom, index):
        self.nom   = nom
        self.index = index

class Programme:
    def __init__(self, instructions): self.instructions = instructions
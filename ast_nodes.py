class Nombre:
    #Représente un nombre : entier et reel
    def __init__(self, valeur):
        self.valeur = valeur

class Texte:
    #Représente une chaîne
    def __init__(self, valeur):
        self.valeur = valeur

class Variable:
    # monVariable
    def __init__(self, nom):
        self.nom = nom

class Affectation:
    #Représente : x = 10
    def __init__(self, nom, expression):
        self.nom = nom
        self.expression = expression

class OperationBinaire:
    #Représente : x + y * 2
    def __init__(self, gauche, operateur, droite):
        self.gauche = gauche
        self.operateur = operateur
        self.droite = droite

class Afficher:
    def __init__(self, expression):
        self.expression = expression

class Si:
    def __init__(self, condition, corps):
        self.condition = condition
        self.corps = corps

class Repeter:
    def __init__(self, nombre, corps):
        self.nombre = nombre
        self.corps = corps

class Programme:
    #Liste d'instructions
    def __init__(self, instructions):
        self.instructions = instructions
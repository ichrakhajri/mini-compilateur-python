# -*- coding: utf-8 -*-
# tests.py - Tests unitaires complets
# Lancer : python tests.py

import io, sys
from lexe import tokeniser
from parser import Parser
from interpreter import Interpreteur
from errors import ErreurLexicale, ErreurSyntaxique, ErreurSemantique


def run(code):
    tokens = tokeniser(code)
    arbre  = Parser(tokens).analyser()
    ancien = sys.stdout
    sys.stdout = buf = io.StringIO()
    Interpreteur().evaluer(arbre)
    sys.stdout = ancien
    return buf.getvalue().strip()

def expect_error(code, type_erreur):
    try:
        run(code)
        raise AssertionError("Aucune erreur levee - attendu " + type_erreur.__name__)
    except type_erreur:
        pass

ok  = []
nok = []

def test(nom, fn):
    try:
        fn()
        ok.append(nom)
        print("  OK  " + nom)
    except Exception as e:
        nok.append(nom)
        print("  XX  " + nom + "  ->  " + str(e))


# -----------------------------------------------------------------------
# Tests existants
# -----------------------------------------------------------------------

def t_variables():
    assert run("x = 7\nafficher(x)") == "7"

def t_calcul_priorite():
    assert run("afficher(3 + 4 * 2)") == "11"

def t_division():
    assert run("afficher(10 / 4)") == "2.5"

def t_texte():
    assert run('afficher("bonjour")') == "bonjour"

def t_concatenation():
    assert run('afficher("a" + "b")') == "ab"

def t_si_vrai():
    assert run("x = 10\nsi x > 5 alors {\n  afficher(\"oui\")\n}") == "oui"

def t_si_faux():
    assert run("x = 1\nsi x > 5 alors {\n  afficher(\"oui\")\n}") == ""

def t_sinon():
    code = "x = 1\nsi x > 5 alors {\n  afficher(\"grand\")\n} sinon {\n  afficher(\"petit\")\n}"
    assert run(code) == "petit"

def t_repeter():
    assert run("repeter 3 {\n  afficher(1)\n}") == "1\n1\n1"

def t_tant_que():
    assert run("x = 0\ntant que x < 3 {\n  x = x + 1\n}\nafficher(x)") == "3"

def t_fonction():
    assert run("fonction double(n) {\n  afficher(n * 2)\n}\ndouble(5)") == "10"

def t_liste_acces():
    assert run("lst = [10, 20, 30]\nafficher(lst[1])") == "20"


# -----------------------------------------------------------------------
# NOUVEAUX TESTS : et / ou
# -----------------------------------------------------------------------

def t_et_vrai():
    # 10 > 0 et 10 < 20 => vrai
    code = "x = 10\nsi x > 0 et x < 20 alors {\n  afficher(\"oui\")\n}"
    assert run(code) == "oui"

def t_et_faux():
    # 10 > 0 et 10 > 20 => faux (deuxieme partie fausse)
    code = "x = 10\nsi x > 0 et x > 20 alors {\n  afficher(\"oui\")\n} sinon {\n  afficher(\"non\")\n}"
    assert run(code) == "non"

def t_ou_vrai():
    # 5 > 10 ou 5 < 10 => vrai (deuxieme partie vraie)
    code = "x = 5\nsi x > 10 ou x < 10 alors {\n  afficher(\"oui\")\n}"
    assert run(code) == "oui"

def t_ou_faux():
    # 5 > 10 ou 5 > 20 => faux
    code = "x = 5\nsi x > 10 ou x > 20 alors {\n  afficher(\"oui\")\n} sinon {\n  afficher(\"non\")\n}"
    assert run(code) == "non"

def t_et_ou_combine():
    # age 25 : adulte actif
    code = "age = 25\nsi age >= 18 et age < 65 alors {\n  afficher(\"actif\")\n}"
    assert run(code) == "actif"


# -----------------------------------------------------------------------
# NOUVEAUX TESTS : comparaison de texte
# -----------------------------------------------------------------------

def t_texte_egal():
    code = 'nom = "Ali"\nsi nom == "Ali" alors {\n  afficher("bonjour Ali")\n}'
    assert run(code) == "bonjour Ali"

def t_texte_different():
    code = 'nom = "Bob"\nsi nom == "Ali" alors {\n  afficher("Ali")\n} sinon {\n  afficher("autre")\n}'
    assert run(code) == "autre"

def t_texte_different_op():
    code = 'a = "x"\nb = "y"\nsi a != b alors {\n  afficher("different")\n}'
    assert run(code) == "different"


# -----------------------------------------------------------------------
# NOUVEAUX TESTS : boucle pour
# -----------------------------------------------------------------------

def t_pour_simple():
    # pour i de 1 a 3 => affiche 1 2 3
    assert run("pour i de 1 a 3 {\n  afficher(i)\n}") == "1\n2\n3"

def t_pour_calcul():
    # pour i de 1 a 4 => affiche i*i
    assert run("pour i de 1 a 4 {\n  afficher(i * i)\n}") == "1\n4\n9\n16"

def t_pour_une_valeur():
    # pour i de 5 a 5 => affiche une seule fois
    assert run("pour i de 5 a 5 {\n  afficher(i)\n}") == "5"

def t_pour_variable_dans_bornes():
    # les bornes peuvent etre des variables
    assert run("debut = 2\nfin = 4\npour i de debut a fin {\n  afficher(i)\n}") == "2\n3\n4"


# -----------------------------------------------------------------------
# NOUVEAUX TESTS : longueur
# -----------------------------------------------------------------------

def t_longueur_liste():
    assert run("notes = [10, 20, 30, 40]\nafficher(longueur(notes))") == "4"

def t_longueur_texte():
    assert run('afficher(longueur("bonjour"))') == "7"

def t_longueur_liste_vide():
    assert run("lst = []\nafficher(longueur(lst))") == "0"

def t_longueur_dans_condition():
    code = "lst = [1, 2, 3]\nsi longueur(lst) > 2 alors {\n  afficher(\"grande liste\")\n}"
    assert run(code) == "grande liste"


# -----------------------------------------------------------------------
# Tests d'erreurs
# -----------------------------------------------------------------------

def t_err_variable_indefinie():
    expect_error("afficher(y)", ErreurSemantique)

def t_err_division_zero():
    expect_error("x = 10 / 0", ErreurSemantique)

def t_err_boucle_infinie():
    expect_error("x = 1\ntant que x > 0 {\n  afficher(x)\n}", ErreurSemantique)

def t_err_index_hors_limites():
    expect_error("lst = [1, 2]\nafficher(lst[5])", ErreurSemantique)

def t_err_syntaxe():
    expect_error("afficher(", ErreurSyntaxique)

def t_err_lexer():
    expect_error("x = @", ErreurLexicale)


# -----------------------------------------------------------------------
# Lancement
# -----------------------------------------------------------------------

if __name__ == "__main__":
    print("\n=== TESTS DE BASE ===")
    test("Variables",           t_variables)
    test("Calcul priorite",     t_calcul_priorite)
    test("Division",            t_division)
    test("Texte",               t_texte)
    test("Concatenation",       t_concatenation)
    test("Si vrai",             t_si_vrai)
    test("Si faux",             t_si_faux)
    test("Sinon",               t_sinon)
    test("Repeter",             t_repeter)
    test("Tant que",            t_tant_que)
    test("Fonction",            t_fonction)
    test("Liste acces",         t_liste_acces)

    print("\n=== TESTS ET / OU ===")
    test("Et - vrai",           t_et_vrai)
    test("Et - faux",           t_et_faux)
    test("Ou - vrai",           t_ou_vrai)
    test("Ou - faux",           t_ou_faux)
    test("Et + Ou combine",     t_et_ou_combine)

    print("\n=== TESTS COMPARAISON TEXTE ===")
    test("Texte egal",          t_texte_egal)
    test("Texte different",     t_texte_different)
    test("Texte != operateur",  t_texte_different_op)

    print("\n=== TESTS BOUCLE POUR ===")
    test("Pour simple",         t_pour_simple)
    test("Pour calcul",         t_pour_calcul)
    test("Pour une valeur",     t_pour_une_valeur)
    test("Pour bornes variables", t_pour_variable_dans_bornes)

    print("\n=== TESTS LONGUEUR ===")
    test("Longueur liste",      t_longueur_liste)
    test("Longueur texte",      t_longueur_texte)
    test("Longueur vide",       t_longueur_liste_vide)
    test("Longueur condition",  t_longueur_dans_condition)

    print("\n=== TESTS ERREURS ===")
    test("Erreur variable",     t_err_variable_indefinie)
    test("Erreur division zero",t_err_division_zero)
    test("Erreur boucle inf",   t_err_boucle_infinie)
    test("Erreur index",        t_err_index_hors_limites)
    test("Erreur syntaxe",      t_err_syntaxe)
    test("Erreur lexer",        t_err_lexer)

    print("\n" + "="*45)
    print("  Resultat : " + str(len(ok)) + " reussi(s)  |  " + str(len(nok)) + " echoue(s)")
    if nok:
        print("  Echecs : " + ", ".join(nok))
    else:
        print("  Tous les tests passent !")
    print("="*45 + "\n")
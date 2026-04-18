# -*- coding: utf-8 -*-
# interface.py
import tkinter as tk
from tkinter import filedialog, scrolledtext
import os

from lexe import tokeniser
from parser import Parser
from interpreter import Interpreteur
from errors import ErreurLexicale, ErreurSyntaxique, ErreurSemantique


class CompilateurApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Mini Compilateur")
        self.root.geometry("1100x700")
        self.root.configure(bg="#1e1e2e")
        self.root.minsize(800, 600)
        self._construire_interface()
        self.root.bind("<Control-Return>", lambda e: self.executer())
        self.root.bind("<Control-t>",      lambda e: self.afficher_tokens())
        self.root.bind("<Control-e>",      lambda e: self.effacer())

    def _construire_interface(self):
        entete = tk.Frame(self.root, bg="#1e1e2e")
        entete.pack(fill="x", padx=16, pady=(12, 0))
        tk.Label(entete, text="Mini Compilateur", font=("Consolas", 18, "bold"),
                 bg="#1e1e2e", fg="#cdd6f4").pack(side="left")
        tk.Label(entete, text="Ctrl+Enter pour executer", font=("Consolas", 9),
                 bg="#1e1e2e", fg="#6c7086").pack(side="right", padx=4)
        tk.Label(self.root,
                 text="si  alors  sinon  repeter  tant que  pour de a  et  ou  fonction  longueur",
                 font=("Consolas", 9), bg="#1e1e2e", fg="#6c7086").pack(pady=(2, 8))

        zone = tk.Frame(self.root, bg="#1e1e2e")
        zone.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        pg = tk.Frame(zone, bg="#1e1e2e")
        pg.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(pg, text="Code source", font=("Consolas", 10, "bold"),
                 bg="#1e1e2e", fg="#89b4fa").pack(anchor="w")
        self.editeur = scrolledtext.ScrolledText(
            pg, font=("Consolas", 12), bg="#181825", fg="#cdd6f4",
            insertbackground="#cdd6f4", selectbackground="#313244",
            relief="flat", bd=0, wrap="none", undo=True)
        self.editeur.pack(fill="both", expand=True, pady=(4, 0))
        self.editeur.insert("1.0", self._exemple_defaut())
        self.editeur.bind("<KeyRelease>", self._colorier_syntaxe)
        self._colorier_syntaxe()

        pd = tk.Frame(zone, bg="#1e1e2e")
        pd.pack(side="right", fill="both", expand=True)
        tk.Label(pd, text="Resultat", font=("Consolas", 10, "bold"),
                 bg="#1e1e2e", fg="#a6e3a1").pack(anchor="w")
        self.sortie = scrolledtext.ScrolledText(
            pd, font=("Consolas", 12), bg="#181825", fg="#a6e3a1",
            insertbackground="#cdd6f4", relief="flat", bd=0, state="disabled")
        self.sortie.pack(fill="both", expand=True, pady=(4, 0))

        barre = tk.Frame(self.root, bg="#1e1e2e")
        barre.pack(fill="x", padx=16, pady=(0, 14))
        boutons = [
            ("Executer",    "#a6e3a1", "#1e1e2e", self.executer),
            ("Ouvrir",      "#89b4fa", "#1e1e2e", self.ouvrir_fichier),
            ("Sauvegarder", "#f9e2af", "#1e1e2e", self.sauvegarder),
            ("Effacer",     "#f38ba8", "#1e1e2e", self.effacer),
            ("Tokens",      "#cba6f7", "#1e1e2e", self.afficher_tokens),
            ("AST",         "#fab387", "#1e1e2e", self.afficher_ast),
        ]
        for texte, bg, fg, cmd in boutons:
            tk.Button(barre, text=texte, font=("Consolas", 10, "bold"),
                      bg=bg, fg=fg, activebackground=fg, activeforeground=bg,
                      relief="flat", bd=0, padx=14, pady=6,
                      cursor="hand2", command=cmd).pack(side="left", padx=(0, 8))

        self.statut = tk.Label(self.root,
            text="  Pret  |  Ctrl+Enter=Executer  Ctrl+T=Tokens  Ctrl+E=Effacer",
            font=("Consolas", 9), bg="#313244", fg="#cdd6f4", anchor="w", padx=10)
        self.statut.pack(fill="x", side="bottom")

    # -- Actions --

    def executer(self):
        code = self.editeur.get("1.0", "end-1c")
        self._vider_sortie()
        try:
            tokens = tokeniser(code)
            arbre  = Parser(tokens).analyser()
            import io, sys
            ancienne_sortie = sys.stdout
            sys.stdout      = tampon = io.StringIO()
            Interpreteur().evaluer(arbre)
            sys.stdout = ancienne_sortie
            resultat   = tampon.getvalue()
            self._ecrire_sortie(resultat if resultat else "Programme execute sans affichage.", "ok")
            self._set_statut("Execution reussie", "#a6e3a1")
        except (ErreurLexicale, ErreurSyntaxique, ErreurSemantique) as e:
            self._ecrire_sortie(str(e), "erreur")
            self._set_statut("Erreur detectee", "#f38ba8")
        except Exception as e:
            self._ecrire_sortie("Erreur inattendue : " + str(e), "erreur")
            self._set_statut("Erreur inattendue", "#f38ba8")

    def afficher_tokens(self):
        code = self.editeur.get("1.0", "end-1c")
        self._vider_sortie()
        try:
            tokens = tokeniser(code)
            lignes = "\n".join(str(t) for t in tokens)
            self._ecrire_sortie(lignes, "info")
            self._set_statut(str(len(tokens)) + " tokens produits", "#cba6f7")
        except ErreurLexicale as e:
            self._ecrire_sortie(str(e), "erreur")
            self._set_statut("Erreur lexicale", "#f38ba8")

    def afficher_ast(self):
        code = self.editeur.get("1.0", "end-1c")
        self._vider_sortie()
        try:
            tokens = tokeniser(code)
            arbre  = Parser(tokens).analyser()
            self._ecrire_sortie(self._ast_vers_texte(arbre), "info")
            self._set_statut("AST affiche", "#fab387")
        except (ErreurLexicale, ErreurSyntaxique) as e:
            self._ecrire_sortie(str(e), "erreur")
            self._set_statut("Erreur", "#f38ba8")

    def _ast_vers_texte(self, noeud, indent=0):
        from ast_nodes import (Nombre, Texte, Variable, Affectation,
                               OperationBinaire, OperationLogique, Afficher,
                               Si, Repeter, TantQue, Pour,
                               DeclarationFonction, AppelFonction,
                               Liste, AccesListe, Programme)
        p = "  " * indent
        if isinstance(noeud, Programme):
            lignes = [p + "Programme (" + str(len(noeud.instructions)) + " instructions)"]
            for i in noeud.instructions:
                lignes.append(self._ast_vers_texte(i, indent + 1))
            return "\n".join(lignes)
        if isinstance(noeud, Nombre):    return p + "Nombre(" + str(noeud.valeur) + ")"
        if isinstance(noeud, Texte):     return p + 'Texte("' + noeud.valeur + '")'
        if isinstance(noeud, Variable):  return p + "Variable(" + noeud.nom + ")"
        if isinstance(noeud, Affectation):
            return p + "Affectation(" + noeud.nom + ")\n" + self._ast_vers_texte(noeud.expression, indent+1)
        if isinstance(noeud, OperationBinaire):
            return (p + "OpBinaire(" + noeud.operateur + ")\n"
                    + self._ast_vers_texte(noeud.gauche, indent+1) + "\n"
                    + self._ast_vers_texte(noeud.droite, indent+1))
        if isinstance(noeud, OperationLogique):
            return (p + "OpLogique(" + noeud.operateur + ")\n"
                    + self._ast_vers_texte(noeud.gauche, indent+1) + "\n"
                    + self._ast_vers_texte(noeud.droite, indent+1))
        if isinstance(noeud, Afficher):
            return p + "Afficher\n" + self._ast_vers_texte(noeud.expression, indent+1)
        if isinstance(noeud, Si):
            txt = p + "Si\n" + p + "  [condition]\n" + self._ast_vers_texte(noeud.condition, indent+2)
            txt += "\n" + p + "  [alors]"
            for i in noeud.corps_si: txt += "\n" + self._ast_vers_texte(i, indent+2)
            if noeud.corps_sinon:
                txt += "\n" + p + "  [sinon]"
                for i in noeud.corps_sinon: txt += "\n" + self._ast_vers_texte(i, indent+2)
            return txt
        if isinstance(noeud, Repeter):
            txt = p + "Repeter\n" + self._ast_vers_texte(noeud.nombre, indent+1)
            for i in noeud.corps: txt += "\n" + self._ast_vers_texte(i, indent+2)
            return txt
        if isinstance(noeud, TantQue):
            txt = p + "TantQue\n" + self._ast_vers_texte(noeud.condition, indent+1)
            for i in noeud.corps: txt += "\n" + self._ast_vers_texte(i, indent+2)
            return txt
        if isinstance(noeud, Pour):
            txt = (p + "Pour " + noeud.variable + "\n"
                   + self._ast_vers_texte(noeud.debut, indent+1) + "\n"
                   + self._ast_vers_texte(noeud.fin,   indent+1))
            for i in noeud.corps: txt += "\n" + self._ast_vers_texte(i, indent+2)
            return txt
        if isinstance(noeud, DeclarationFonction):
            txt = p + "Fonction " + noeud.nom + "(" + ", ".join(noeud.params) + ")"
            for i in noeud.corps: txt += "\n" + self._ast_vers_texte(i, indent+1)
            return txt
        if isinstance(noeud, AppelFonction):
            txt = p + "AppelFonction(" + noeud.nom + ")"
            for a in noeud.arguments: txt += "\n" + self._ast_vers_texte(a, indent+1)
            return txt
        if isinstance(noeud, Liste):
            txt = p + "Liste"
            for e in noeud.elements: txt += "\n" + self._ast_vers_texte(e, indent+1)
            return txt
        if isinstance(noeud, AccesListe):
            return p + "AccesListe(" + noeud.nom + ")\n" + self._ast_vers_texte(noeud.index, indent+1)
        return p + type(noeud).__name__

    def ouvrir_fichier(self):
        chemin = filedialog.askopenfilename(
            title="Ouvrir un fichier",
            filetypes=[("Fichiers texte", "*.txt"), ("Tous les fichiers", "*.*")])
        if chemin:
            with open(chemin, 'r', encoding='utf-8') as f:
                contenu = f.read()
            self.editeur.delete("1.0", "end")
            self.editeur.insert("1.0", contenu)
            self._colorier_syntaxe()
            self._set_statut("Fichier ouvert : " + os.path.basename(chemin), "#89b4fa")

    def sauvegarder(self):
        chemin = filedialog.asksaveasfilename(
            title="Sauvegarder", defaultextension=".txt",
            filetypes=[("Fichiers texte", "*.txt")])
        if chemin:
            with open(chemin, 'w', encoding='utf-8') as f:
                f.write(self.editeur.get("1.0", "end-1c"))
            self._set_statut("Sauvegarde : " + os.path.basename(chemin), "#f9e2af")

    def effacer(self):
        self.editeur.delete("1.0", "end")
        self._vider_sortie()
        self._set_statut("Editeur efface", "#6c7086")

    # -- Coloration syntaxique --

    def _colorier_syntaxe(self, event=None):
        import re
        for tag in ["mot_cle", "nombre", "texte", "comment", "operateur"]:
            self.editeur.tag_remove(tag, "1.0", "end")
        self.editeur.tag_config("mot_cle",   foreground="#cba6f7")
        self.editeur.tag_config("nombre",    foreground="#fab387")
        self.editeur.tag_config("texte",     foreground="#a6e3a1")
        self.editeur.tag_config("comment",   foreground="#6c7086")
        self.editeur.tag_config("operateur", foreground="#89dceb")

        contenu = self.editeur.get("1.0", "end")

        # Mots-cles avec les nouveaux
        mots = ["si", "alors", "sinon", "afficher", "repeter",
                "tant", "que", "pour", "de", "a",
                "et", "ou", "fonction", "longueur"]
        for mot in mots:
            for m in re.finditer(r'\b' + mot + r'\b', contenu):
                self.editeur.tag_add("mot_cle", "1.0+" + str(m.start()) + "c", "1.0+" + str(m.end()) + "c")

        for m in re.finditer(r'\b\d+(\.\d+)?\b', contenu):
            self.editeur.tag_add("nombre", "1.0+" + str(m.start()) + "c", "1.0+" + str(m.end()) + "c")

        for m in re.finditer(r'"[^"]*"', contenu):
            self.editeur.tag_add("texte", "1.0+" + str(m.start()) + "c", "1.0+" + str(m.end()) + "c")

        for m in re.finditer(r'#.*', contenu):
            self.editeur.tag_add("comment", "1.0+" + str(m.start()) + "c", "1.0+" + str(m.end()) + "c")

        for m in re.finditer(r'/\*.*?\*/', contenu, re.DOTALL):
            self.editeur.tag_add("comment", "1.0+" + str(m.start()) + "c", "1.0+" + str(m.end()) + "c")

        for m in re.finditer(r'[+\-*/=<>!]+', contenu):
            self.editeur.tag_add("operateur", "1.0+" + str(m.start()) + "c", "1.0+" + str(m.end()) + "c")

    # -- Utilitaires --

    def _vider_sortie(self):
        self.sortie.config(state="normal")
        self.sortie.delete("1.0", "end")
        self.sortie.config(state="disabled")

    def _ecrire_sortie(self, texte, mode="ok"):
        couleurs = {"ok": "#a6e3a1", "erreur": "#f38ba8", "info": "#cba6f7"}
        self.sortie.config(state="normal", fg=couleurs.get(mode, "#cdd6f4"))
        self.sortie.insert("end", texte)
        self.sortie.config(state="disabled")

    def _set_statut(self, message, couleur="#cdd6f4"):
        self.statut.config(text="  " + message, fg=couleur)

    def _exemple_defaut(self):
        return """# Programme de demonstration complet
x = 10
y = 3
afficher(x + y * 2)

# si / sinon
si x > y alors {
    afficher("x est plus grand")
} sinon {
    afficher("y est plus grand")
}

# et / ou dans les conditions
age = 20
si age >= 18 et age < 65 alors {
    afficher("adulte actif")
}

# boucle pour
pour i de 1 a 5 {
    afficher(i)
}

# tant que
compteur = 3
tant que compteur > 0 {
    afficher(compteur)
    compteur = compteur - 1
}

# longueur d'une liste
notes = [15, 18, 12, 20, 9]
afficher(longueur(notes))

# comparaison de texte
nom = "Ali"
si nom == "Ali" alors {
    afficher("Bonjour Ali !")
}

# fonction
fonction carre(n) {
    afficher(n * n)
}
carre(7)"""


def lancer():
    root = tk.Tk()
    app  = CompilateurApp(root)
    root.mainloop()
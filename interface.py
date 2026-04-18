import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os

from lexe import tokeniser
from parser import Parser
from interpreter import Interpreteur
from errors import ErreurLexicale, ErreurSyntaxique, ErreurSemantique


class CompilateurApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Mini Compilateur")
        self.root.geometry("1000x680")
        self.root.configure(bg="#1e1e2e")
        self.root.minsize(800, 600)

        self._construire_interface()

    # ------------------------------------------
    # CONSTRUCTION DE L'INTERFACE
    # ------------------------------------------

    def _construire_interface(self):

        # ── Titre ──
        titre = tk.Label(
            self.root,
            text="Mini Compilateur",
            font=("Consolas", 18, "bold"),
            bg="#1e1e2e", fg="#cdd6f4"
        )
        titre.pack(pady=(14, 4))

        sous_titre = tk.Label(
            self.root,
            text="Écris ton code, clique sur Exécuter",
            font=("Consolas", 10),
            bg="#1e1e2e", fg="#6c7086"
        )
        sous_titre.pack(pady=(0, 10))

        # ── Zone principale (éditeur + résultat) ──
        zone_principale = tk.Frame(self.root, bg="#1e1e2e")
        zone_principale.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        # Panneau gauche — éditeur
        panneau_gauche = tk.Frame(zone_principale, bg="#1e1e2e")
        panneau_gauche.pack(side="left", fill="both", expand=True, padx=(0, 8))

        label_code = tk.Label(
            panneau_gauche, text="Code source",
            font=("Consolas", 10, "bold"),
            bg="#1e1e2e", fg="#89b4fa"
        )
        label_code.pack(anchor="w")

        self.editeur = scrolledtext.ScrolledText(
            panneau_gauche,
            font=("Consolas", 12),
            bg="#181825", fg="#cdd6f4",
            insertbackground="#cdd6f4",
            selectbackground="#313244",
            relief="flat", bd=0,
            wrap="none",
            undo=True
        )
        self.editeur.pack(fill="both", expand=True, pady=(4, 0))
        self.editeur.insert("1.0", self._exemple_defaut())
        self.editeur.bind("<KeyRelease>", self._colorier_syntaxe)

        # Panneau droit — résultat
        panneau_droit = tk.Frame(zone_principale, bg="#1e1e2e")
        panneau_droit.pack(side="right", fill="both", expand=True)

        label_resultat = tk.Label(
            panneau_droit, text="Résultat",
            font=("Consolas", 10, "bold"),
            bg="#1e1e2e", fg="#a6e3a1"
        )
        label_resultat.pack(anchor="w")

        self.sortie = scrolledtext.ScrolledText(
            panneau_droit,
            font=("Consolas", 12),
            bg="#181825", fg="#a6e3a1",
            insertbackground="#cdd6f4",
            relief="flat", bd=0,
            state="disabled"
        )
        self.sortie.pack(fill="both", expand=True, pady=(4, 0))

        # ── Barre de boutons ──
        barre = tk.Frame(self.root, bg="#1e1e2e")
        barre.pack(fill="x", padx=16, pady=(0, 14))

        boutons = [
            ("▶  Exécuter",   "#a6e3a1", "#1e1e2e", self.executer),
            ("📂  Ouvrir",    "#89b4fa", "#1e1e2e", self.ouvrir_fichier),
            ("💾  Sauvegarder","#f9e2af", "#1e1e2e", self.sauvegarder),
            ("🗑  Effacer",   "#f38ba8", "#1e1e2e", self.effacer),
            ("🔍  Tokens",    "#cba6f7", "#1e1e2e", self.afficher_tokens),
        ]

        for texte, bg, fg, cmd in boutons:
            btn = tk.Button(
                barre, text=texte,
                font=("Consolas", 10, "bold"),
                bg=bg, fg=fg,
                activebackground=fg, activeforeground=bg,
                relief="flat", bd=0,
                padx=14, pady=6,
                cursor="hand2",
                command=cmd
            )
            btn.pack(side="left", padx=(0, 8))

        # ── Barre de statut ──
        self.statut = tk.Label(
            self.root,
            text="Prêt",
            font=("Consolas", 9),
            bg="#313244", fg="#cdd6f4",
            anchor="w", padx=10
        )
        self.statut.pack(fill="x", side="bottom")

    # ------------------------------------------
    # ACTIONS
    # ------------------------------------------

    def executer(self):
        code = self.editeur.get("1.0", "end-1c")
        self._vider_sortie()

        try:
            tokens = tokeniser(code)
            arbre  = Parser(tokens).analyser()

            # Redirige print() vers la zone de sortie
            import io, sys
            ancienne_sortie = sys.stdout
            sys.stdout = tampon = io.StringIO()

            Interpreteur().evaluer(arbre)

            sys.stdout = ancienne_sortie
            resultat = tampon.getvalue()

            self._ecrire_sortie(resultat if resultat else "Programme exécuté sans affichage.", "ok")
            self._set_statut("Exécution réussie", "#a6e3a1")

        except (ErreurLexicale, ErreurSyntaxique, ErreurSemantique) as e:
            self._ecrire_sortie(str(e), "erreur")
            self._set_statut("Erreur détectée", "#f38ba8")

        except Exception as e:
            self._ecrire_sortie(f"Erreur inattendue : {e}", "erreur")
            self._set_statut("Erreur inattendue", "#f38ba8")

    def afficher_tokens(self):
        code = self.editeur.get("1.0", "end-1c")
        self._vider_sortie()
        try:
            tokens = tokeniser(code)
            lignes = "\n".join(str(t) for t in tokens)
            self._ecrire_sortie(lignes, "info")
            self._set_statut(f"{len(tokens)} tokens produits", "#cba6f7")
        except ErreurLexicale as e:
            self._ecrire_sortie(str(e), "erreur")
            self._set_statut("Erreur lexicale", "#f38ba8")

    def ouvrir_fichier(self):
        chemin = filedialog.askopenfilename(
            title="Ouvrir un fichier",
            filetypes=[("Fichiers texte", "*.txt"), ("Tous les fichiers", "*.*")]
        )
        if chemin:
            with open(chemin, 'r', encoding='utf-8') as f:
                contenu = f.read()
            self.editeur.delete("1.0", "end")
            self.editeur.insert("1.0", contenu)
            self._set_statut(f"Fichier ouvert : {os.path.basename(chemin)}", "#89b4fa")

    def sauvegarder(self):
        chemin = filedialog.asksaveasfilename(
            title="Sauvegarder",
            defaultextension=".txt",
            filetypes=[("Fichiers texte", "*.txt")]
        )
        if chemin:
            with open(chemin, 'w', encoding='utf-8') as f:
                f.write(self.editeur.get("1.0", "end-1c"))
            self._set_statut(f"Sauvegardé : {os.path.basename(chemin)}", "#f9e2af")

    def effacer(self):
        self.editeur.delete("1.0", "end")
        self._vider_sortie()
        self._set_statut("Éditeur effacé", "#6c7086")

    # ------------------------------------------
    # COLORATION SYNTAXIQUE
    # ------------------------------------------

    def _colorier_syntaxe(self, event=None):
        import re
        self.editeur.tag_remove("mot_cle", "1.0", "end")
        self.editeur.tag_remove("nombre",  "1.0", "end")
        self.editeur.tag_remove("texte",   "1.0", "end")
        self.editeur.tag_remove("comment", "1.0", "end")

        self.editeur.tag_config("mot_cle", foreground="#cba6f7")
        self.editeur.tag_config("nombre",  foreground="#fab387")
        self.editeur.tag_config("texte",   foreground="#a6e3a1")
        self.editeur.tag_config("comment", foreground="#6c7086")

        contenu = self.editeur.get("1.0", "end")

        # Mots-clés
        for mot in ["si", "alors", "sinon", "afficher", "repeter"]:
            for m in re.finditer(rf'\b{mot}\b', contenu):
                debut = f"1.0+{m.start()}c"
                fin   = f"1.0+{m.end()}c"
                self.editeur.tag_add("mot_cle", debut, fin)

        # Nombres
        for m in re.finditer(r'\b\d+(\.\d+)?\b', contenu):
            self.editeur.tag_add("nombre", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

        # Textes entre guillemets
        for m in re.finditer(r'"[^"]*"', contenu):
            self.editeur.tag_add("texte", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

        # Commentaires
        for m in re.finditer(r'#.*', contenu):
            self.editeur.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    # ------------------------------------------
    # UTILITAIRES
    # ------------------------------------------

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
        self.statut.config(text=f"  {message}", fg=couleur)

    def _exemple_defaut(self):
        return """# Exemple de programme
x = 10
y = 5
z = x + y * 2
afficher(z)

si x > y alors {
    afficher("x est plus grand")
}

repeter 3 {
    afficher("bonjour")
}"""


# ------------------------------------------
# LANCEMENT
# ------------------------------------------

def lancer():
    root = tk.Tk()
    app = CompilateurApp(root)
    root.mainloop()
from PIL import Image

# Fonction qui convertit un tableau d'entiers binaires (0 ou 1) en valeur décimale
def bin2dec(binaire) :
    """Convertit une liste de bits [0, 1, ...] en un entier décimal."""
    res = 0
    longueur = len(binaire)
    for i in range(longueur):
       # Chaque bit est multiplié par sa puissance de 2 correspondante
       res += binaire[i] * 2**(longueur - 1 - i)
    return res

# --- 1. Ouvrir l'image et déterminer le mode ---
try:
    png = Image.open("stegano.png")
except FileNotFoundError:
    print("Erreur : Le fichier 'stegano.png' est introuvable.")
    exit()
    
pixels = png.getdata()

# Déterminer le nombre de valeurs par pixel (3 pour RGB, 4 pour RGBA)
mode = png.mode
if mode == 'RGB':
    nb_val = 3
elif mode == 'RGBA':
    nb_val = 4
else:
    # Utiliser 3 par défaut si le format est inconnu (ex: L pour niveaux de gris)
    print(f"Format d'image non standard ({mode}). Utilisation de 3 canaux par défaut.")
    nb_val = 3

# --- 2. Récupérer tous les LSB de l'image ---
liste_bits = []

# Pour tous les pixels, extraire le LSB de chaque composante
for rgb in pixels :
    # Si le pixel a moins de composantes que nb_val, on continue avec ce qu'on a
    if len(rgb) < 3:
        continue # Ignorer les pixels incomplets
        
    # Lecture des composantes R, G, B
    liste_bits.append(rgb[0] % 2)
    liste_bits.append(rgb[1] % 2)
    liste_bits.append(rgb[2] % 2)
    
    # Lecture de la composante Alpha (si RGBA)
    if nb_val == 4 and len(rgb) == 4:
        liste_bits.append(rgb[3] % 2)

# --- 3. Dévoilement du texte avec détection de fin de chaîne ---
texte_cache = ""
nb_bits_par_caractere = 8

# Itérer sur la liste de bits par blocs de 8
for i in range(len(liste_bits) // nb_bits_par_caractere):
    
    index_debut = nb_bits_par_caractere * i
    index_fin = nb_bits_par_caractere * (i + 1)
    
    # Récupérer les 8 bits du caractère actuel
    huit_bits = liste_bits[index_debut:index_fin]
    
    # Vérification pour éviter les erreurs si la division n'était pas parfaite
    if len(huit_bits) < nb_bits_par_caractere:
        break
        
    # Convertir en valeur décimale
    valeur_dec = bin2dec(huit_bits)
    
    # Condition d'arrêt cruciale : vérifier le caractère de fin de chaîne (ASCII NUL = 0)
    if valeur_dec == 0:
        break # Le message est terminé
        
    # Sinon, ajouter le caractère au texte
    texte_cache += chr(valeur_dec)

print("--- Résultat du Décodage LSB ---")
print(texte_cache)
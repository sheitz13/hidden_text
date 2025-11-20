from PIL import Image

# 1. Définir le texte à cacher
texte = "Entrez ici le texte que vous voulez cacher. Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting, remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing Lorem Ipsum passages, and more recently with desktop publishing software like Aldus PageMaker including versions of Lorem Ipsum.Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting, remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing Lorem Ipsum passages, and more recently with desktop publishing software like Aldus PageMaker including versions of Lorem Ipsum.Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting, remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing Lorem Ipsum passages, and more recently with desktop publishing software like Aldus PageMaker including versions of Lorem Ipsum."

# 2. Ouvrir l'image et déterminer son mode
png = Image.open("rocket.png")
pixels = png.getdata()
larg, haut = png.size

# Déterminer le nombre de valeurs par pixel (nb_val)
mode = png.mode
if mode == 'RGB':
    nb_val = 3
elif mode == 'RGBA':
    nb_val = 4
else:
    # Pour d'autres formats non gérés, on pourrait stopper ou forcer 3
    print(f"Attention : Format d'image non standard ({mode}). Utilisation de 3 canaux.")
    nb_val = 3


# 3. Préparer la chaîne binaire du message
texte_bin = ""
for car in texte:
    # Convertir chaque caractère en sa représentation binaire sur 8 bits
    texte_bin += str('{0:08b}'.format(ord(car)))

# Ajout du marqueur de fin de chaîne (ASCII NUL = 00000000). C'est le point clé de la correction.
texte_bin += "00000000"

longueur_message_bits = len(texte_bin)
capacite_bits_image = len(pixels) * nb_val

if longueur_message_bits > capacite_bits_image:
    print(f"Erreur: Le message ({longueur_message_bits} bits) est trop long pour l'image ({capacite_bits_image} bits).")
    exit()

# Variables de suivi
index_bit = 0
index_pixel = 0

# 4. Encodage du message dans les LSB des pixels
for index_pixel in range(len(pixels)):
    # Si tous les bits du message ont été encodés, on arrête de modifier
    if index_bit >= longueur_message_bits:
        break

    # Récupérer les valeurs du pixel actuel
    rgb = list(pixels[index_pixel])
    
    # Déterminer la liste des composantes à modifier (selon nb_val)
    # Assure que nous ne modifions pas plus de composants que l'image n'en a
    composantes_a_modifier = rgb[:nb_val]
    
    v = [] # Nouvelle liste de valeurs pour le pixel

    # Parcourir chaque composante (R, G, B, et potentiellement A)
    for j in range(nb_val):
        
        # Si on a encore des bits du message à encoder
        if index_bit < longueur_message_bits:
            
            valeur_composante = composantes_a_modifier[j]
            bit_message = int(texte_bin[index_bit])
            
            # Si le bit de poids faible (parité) ne correspond pas au bit du message, modifier la valeur de la composante
            if (valeur_composante % 2 != bit_message):
                # Correction pour éviter de dépasser 255 ou de descendre sous 0
                if valeur_composante >= 255:
                    valeur_composante -= 1
                else:
                    valeur_composante += 1
            
            v.append(valeur_composante)
            index_bit += 1
        
        else:
            # S'il n'y a plus de message, on conserve la valeur originale
            v.append(composantes_a_modifier[j])


    # Si l'image est RGBA mais qu'on n'a modifié que 3 canaux (ou vice-versa), on complète le tuple
    if len(v) < len(rgb):
        v.extend(rgb[len(v):])
        
    # Mettre à jour le pixel dans l'image
    col = index_pixel % larg
    row = index_pixel // larg
    png.putpixel((col,row), tuple(v))


# 5. Sauvegarder la nouvelle image
png.save('stegano.png')

print(f"Nouvelle image : stegano.png (utilisé {index_pixel + 1} pixels pour {longueur_message_bits} bits)")
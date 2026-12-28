# RoseCare : guide d'installation

Application du projet : score de risque du cancer du sein, expliqué par un ANN.

## 1. Installer (une seule fois)

1. Installer **Python 3.12** depuis https://www.python.org/downloads/ et cocher **Add Python to PATH**. Python 3.11 ne marche pas.
2. Décompresser le ZIP (clic droit, puis **Extraire tout**).
3. Ouvrir le dossier `RoseCare`, faire un clic droit, puis **Ouvrir dans le Terminal**.
4. Installer les bibliothèques (Internet nécessaire, cela peut prendre plusieurs minutes) :

```
python -m pip install -r app/requirements.txt
```

## 2. Lancer l'application

```
python -m streamlit run app/app.py
```

- Si le terminal demande un e-mail, appuyer sur Entrée.
- Ouvrir l'adresse `http://localhost:8501` dans **Edge**.
- Pour arrêter : `Ctrl + C` dans le terminal.

## 3. Activer Rosa, l'assistante (facultatif)

Sans clé, tout marche sauf Rosa.

1. Créer sa propre clé gratuite : https://aistudio.google.com/apikey
2. La coller dans la page **Assistant**. Elle est gardée jusqu'à la fermeture de la page.

Pour ne pas la recoller à chaque fois : dans le dossier `.streamlit`, copier `secrets.toml.example`, renommer la copie
`secrets.toml`, puis remplacer `your-key-here` par la clé. Ne jamais partager ce fichier.

Pour parler à Rosa, cliquer sur le micro en bas à droite et accepter l'autorisation du navigateur.
Ne jamais donner les données d'un vrai patient : les messages et les enregistrements sont envoyés à Google.

## 4. En cas de problème

| Problème | Solution |
|---|---|
| `python` n'est pas reconnu | Réinstaller Python en cochant **Add Python to PATH** |
| Plusieurs versions de Python | Remplacer `python` par `py -3.12` dans les commandes |
| `No module named ...` | Refaire l'installation des bibliothèques |
| `Port 8501 is already in use` | Ajouter `--server.port 8502` à la fin de la commande, puis ouvrir `http://localhost:8502` |
| Rosa répond que Gemini est occupé ou que la limite est atteinte | Attendre un peu, puis réessayer |
| Le micro ne marche pas | Utiliser l'adresse `localhost` et autoriser le micro |

L'historique de la page **Pipeline** est vide au début : il se remplit au premier lancement du pipeline.

Projet étudiant, pas un dispositif médical : le médecin décide toujours.

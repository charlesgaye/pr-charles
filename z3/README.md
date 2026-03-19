# PR Charles

Ce dossier est le regroupement d'un ensemble de fichiers python qui utilisent la bibliothèque de z3 (solveur SMT) pour répondre à un problème de contraintes, issu de la vérification de règles sur des Gmaps.

## Objectifs

Etant donné une règle r définie par L,K et R est-il possible de recontruire des Gmaps G et H, telles que H = r(G). En particulier, on voudrait savoir s'il est possible d'obtenir des objets non dégénérés à partir de ces Gmaps. Mais aussi, s'il en existe, on voudrait pouvoir présenter des Gmaps associées à des objets dégénérés.

## Avancés

A ce stade, un certains nombres de représentation du problème sous contraintes ont été définies. Chacune de ces représentations est donnée par une classe, créée dans un fichier dont le nom identifie la méthode utilisée. Le fichier z3-method-comparison.py permet de tester ces différentes méthodes, et de pouvoir comparer leurs temps d'exécution. 

La meilleure méthode mise en place est construite sur le modèle défini par GmapAlphaFuncNaive.py, cette méthode a été développé pour répondre à notre problème principal dans le fichier Gmap.py. Celui-ci défini entièrement les objets nécessaires au problème, et la résolution de celui-ci est effectué par la classe Main. Le paramétrage du problème et son exécution sont entièrement intégré au fichier z3-proof-of-concept.py.

## Utilisation

Un fichier main est donné, celui-ci dispose de l'ensemble des classes. Toutes les classes ont le même nom GmapMatrix, permettant une utilisation facile pour faire des comparaisons de performances. De p^lus, le fichier main possède un exemple d'appel des fonctions check et extract_model présentent dans chaque classe. Ces focntions permettent respictevement la vérification d'un problème donné et le renvoi d'une instance correcte pour le problème. Enfin, il est possible de visualiser les Gmaps à l'aide de grahwiz, qui nécessite une installation.

## Installation de graphwiz

Se référer à cette page : https://pypi.org/project/graphviz/

% Jeanne Provost (2208532)
% Isabella Santacruz (2204379)

include "globals.mzn"; 

%-----------------------------------------------------------------------------%
% Données
%-----------------------------------------------------------------------------%

% Nombre de tâches
int: n;
% Durée maximal du projet
int: m;
% Limite de ressources pouvant être partagées entre les tâches en cours
int: limite;

% Durée des tâches
array[1..n] of 1..m: duree_tache;
% Ressources requises par les tâches
array[1..n] of 1..m: ressource_tache;

%-----------------------------------------------------------------------------%
% Variables de décisions
%-----------------------------------------------------------------------------%

array[1..n] of var 1..m: debut_tache; % Début des tâches
array[1..n] of var 1..m: fin_tache; % Fin des tâches

%-----------------------------------------------------------------------------%
% Objectif
%-----------------------------------------------------------------------------%

% Fin du projet
var int: fin_projet;

%-----------------------------------------------------------------------------%
% Partie étudiant
%-----------------------------------------------------------------------------%
% Contrainte limite ressources (énergie)
constraint cumulative(debut_tache, duree_tache, ressource_tache, limite);

% Contrainte démarrage simultané
array[int] of int: lbound = [ 0 | i in 1..m];
array[int] of int: ubound = [ 2 | i in 1..m];
array[int] of int: cover = [ i | i in 1..m];

constraint global_cardinality(debut_tache, cover, lbound, ubound);

% fin_projet
fin_tache = [debut_tache[i] + duree_tache[i] | i in 1..n];
fin_projet = max(fin_tache);

solve minimize fin_projet;

%-----------------------------------------------------------------------------%

output [
  "Envergure du projet  : ", show(fin_projet), "\n",
  "Début des tâches     : ", show(debut_tache), "\n",
  "Fin des tâches       : ", show(fin_tache), "\n",
];
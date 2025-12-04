import glob
import json
import matplotlib.pyplot as plt
import numpy as np


def compute_move_times1(json_path: str, agent_name: str):
    """
    Lit le fichier JSON de partie de Hex et calcule
    un temps moyen par tour (pair de coups) en faisant
    la moyenne des temps pris par les deux joueurs.

    Retourne :
    - player_names : {agent_name: agent_name}
    - times_per_player : {agent_name: [tours_times]}
    """
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    steps = data["steps"]
    if len(steps) < 2:
        raise ValueError("Il faut au moins deux steps pour calculer des temps.")

    # 1) Temps utilisé à CHAQUE coup (un joueur à la fois)
    moves_times = []

    for i in range(1, len(steps)):
        prev_step = steps[i - 1]
        cur_step = steps[i]

        # Joueur qui vient de jouer entre prev_step et cur_step
        current_player_id = str(prev_step["next_player"]["id"])

        prev_rt = float(prev_step["remaining_time"][current_player_id])
        cur_rt = float(cur_step["remaining_time"][current_player_id])

        time_used = prev_rt - cur_rt
        if time_used < 0:
            time_used = 0.0  # sécurité

        moves_times.append(time_used)

    # 2) Temps moyen par tour = moyenne de 2 coups consécutifs
    tour_times = []
    i = 0
    while i < len(moves_times):
        if i + 1 < len(moves_times):
            avg = (moves_times[i] + moves_times[i + 1]) / 2.0
            tour_times.append(avg)
            i += 2
        else:
            # Dernier coup sans pair (partie finie) : on le garde tel quel
            tour_times.append(moves_times[i])
            i += 1

    # 3) Interface compatible avec ton main
    player_names = {agent_name: agent_name}
    times_per_player = {agent_name: tour_times}
    return player_names, times_per_player


def compute_move_times_min(json_paths, agent_name: str):
    """
    Calcule les temps moyens par tour pour un agent en combinant
    plusieurs fichiers JSON (__REC__Agent2-1.json, __REC__Agent2-2.json, ...).

    - Pour chaque partie :
        * on calcule le temps utilisé à chaque coup (différence de remaining_time)
        * on regroupe les coups deux par deux (tour) en prenant la moyenne
    - Ensuite on fait la moyenne des temps de tour entre les différentes parties,
      en ne considérant que le nombre minimal de tours parmi ces parties.

    Retourne :
        player_names : {agent_name: agent_name}
        times_per_player : {agent_name: [t1, t2, ..., t_min]}
    """
    # Autoriser un seul chemin (string) ou une liste
    if isinstance(json_paths, str):
        json_paths = [json_paths]

    all_tour_times = []  # liste de listes : une liste par partie
    names = []

    for path in json_paths:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        steps = data["steps"]
        if len(steps) < 2:
            continue  # partie trop courte, on ignore

        # --- 1) Temps utilisé à chaque coup (un joueur à la fois) ---
        moves_times = []

        for i in range(1, len(steps)):
            prev_step = steps[i - 1]
            cur_step = steps[i]

            # Joueur qui vient de jouer entre prev_step et cur_step
            current_player_id = str(prev_step["next_player"]["id"])

            prev_rt = float(prev_step["remaining_time"][current_player_id])
            cur_rt = float(cur_step["remaining_time"][current_player_id])

            time_used = prev_rt - cur_rt
            if time_used < 0:
                time_used = 0.0  # sécurité

            moves_times.append(time_used)

        # --- 2) Temps moyen par tour (2 coups) pour cette partie ---
        tour_times = []
        j = 0
        while j < len(moves_times):
            if j + 1 < len(moves_times):
                avg = (moves_times[j] + moves_times[j + 1]) / 2.0
                tour_times.append(avg)
                j += 2
            else:
                # Coup isolé (partie finie), on le garde tel quel
                tour_times.append(moves_times[j])
                j += 1

        if tour_times:  # si la partie n’est pas vide
            all_tour_times.append(tour_times)
            names.append(path)

    if not all_tour_times:
        # Aucun tour valide
        player_names = {agent_name: agent_name}
        times_per_player = {agent_name: []}
        return player_names, times_per_player

    # --- 3) Moyenne coup par coup entre parties ---
    # On tronque à la longueur minimale
    min_len = min(len(lst) for lst in all_tour_times)
    # for i in range(len(all_tour_times)):
    #     print(len(all_tour_times[i]), names[i])

    avg_tour_times = []
    for k in range(min_len):
        avg_k = sum(lst[k] for lst in all_tour_times) / len(all_tour_times)
        avg_tour_times.append(avg_k)

    player_names = {agent_name: agent_name}
    times_per_player = {agent_name: avg_tour_times}
    return player_names, times_per_player


def compute_move_times_max(json_paths, agent_name: str):
    """
    Calcule les temps moyens par tour pour un agent en combinant
    plusieurs fichiers JSON (__REC__Agent2-1.json, __REC__Agent2-2.json, ...).

    - Pour chaque partie :
        * on calcule le temps utilisé à chaque coup (différence de remaining_time)
        * on regroupe les coups deux par deux (tour) en prenant la moyenne
    - Ensuite on fait la moyenne des temps de tour entre les différentes parties.
      On garde:
        * jusqu'à 30 tours si au moins une partie a >= 30 tours,
        * sinon jusqu'au nombre maximal de tours disponible.

      Pour chaque indice de tour k, on moyenne uniquement sur les parties
      qui ont un tour k (on n'utilise pas les parties plus courtes).
    """
    if isinstance(json_paths, str):
        json_paths = [json_paths]

    all_tour_times = []  # liste de listes : une liste par partie
    names = []

    for path in json_paths:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        steps = data["steps"]
        if len(steps) < 2:
            continue  # partie trop courte

        # 1) Temps utilisé à chaque coup
        moves_times = []
        for i in range(1, len(steps)):
            prev_step = steps[i - 1]
            cur_step = steps[i]

            current_player_id = str(prev_step["next_player"]["id"])

            prev_rt = float(prev_step["remaining_time"][current_player_id])
            cur_rt = float(cur_step["remaining_time"][current_player_id])

            time_used = prev_rt - cur_rt
            if time_used < 0:
                time_used = 0.0
            moves_times.append(time_used)

        # 2) Temps moyen par tour pour cette partie
        tour_times = []
        j = 0
        while j < len(moves_times):
            if j + 1 < len(moves_times):
                avg = (moves_times[j] + moves_times[j + 1]) / 2.0
                tour_times.append(avg)
                j += 2
            else:
                tour_times.append(moves_times[j])
                j += 1

        if tour_times:
            all_tour_times.append(tour_times)
            names.append(path)

    if not all_tour_times:
        player_names = {agent_name: agent_name}
        times_per_player = {agent_name: []}
        return player_names, times_per_player

    # --- 3) Moyenne coup par coup entre parties ---
    # On va jusqu'à la longueur maximale
    max_len = max(len(lst) for lst in all_tour_times)

    # for i in range(len(all_tour_times)):
    #     print( names[i], all_tour_times[i], '\n', '\n')

    avg_tour_times = []
    for k in range(max_len):
        # On prend uniquement les parties qui ont un tour k
        valeurs_k = [lst[k] for lst in all_tour_times if len(lst) > k]
        if not valeurs_k:
            # Si aucune partie n'a ce tour, on passe
            continue
        avg_k = sum(valeurs_k) / len(valeurs_k)
        avg_tour_times.append(avg_k)

    player_names = {agent_name: agent_name}
    times_per_player = {agent_name: avg_tour_times}
    return player_names, times_per_player



def print_average_times(player_names, times_per_player):
    """
    Affiche le temps moyen par tour pour chaque "agent".
    """
    print("Temps moyen par tour :")
    for key, times in times_per_player.items():
        name = player_names[key]
        if times:
            avg = sum(times) / len(times)
            median = np.median(times)
            print(f"- {name} : temps moyen de {avg:.3f} s et médian de {median:.3f} s sur {len(times)} tours")
        else:
            print(f"- {name} : aucun tour")


# def plot_times(player_names, times_per_player):
#     """
#     Trace avec matplotlib :
#     - l'évolution du temps moyen par tour pour chaque agent
#     - un graphe des temps moyens globaux
#     """
#     # 1) Évolution du temps moyen par tour
#     plt.figure()
#     for key, times in times_per_player.items():
#         if not times:
#             continue
#         name = player_names[key]
#         tours = list(range(1, len(times) + 1))
#         plt.plot(tours, times, marker="o", label=name)

#     plt.xlabel("Numéro du tour")
#     plt.ylabel("Temps moyen utilisé (s)")
#     # plt.title("Évolution du temps moyen par tour")
#     plt.grid(True)
#     plt.legend()
#     plt.tight_layout()
#     plt.show()

#     # 2) Temps moyen global par agent
#     plt.figure()
#     labels = []
#     avgs = []
#     for key, times in times_per_player.items():
#         if times:
#             labels.append(player_names[key])
#             avgs.append(sum(times) / len(times))

#     if labels:
#         plt.bar(labels, avgs)
#         plt.ylabel("Temps moyen par tour (s)")
#         # plt.title("Temps moyen par tour par agent")
#         plt.tight_layout()
#         plt.show()

def plot_times(player_names, times_per_player):
    """
    Trace avec matplotlib :
    - l'évolution du temps moyen par tour pour chaque agent
    - une droite de régression linéaire pour chaque agent
    - un graphe des temps moyens globaux
    """
    # 1) Évolution du temps moyen par tour + régression
    plt.figure()
    colors = ["forestgreen", "lime", "mediumvioletred", "fuchsia", "orange", "gold"]
    i = 0
    for key, times in times_per_player.items():
        if not times:
            continue

        name = player_names[key]
        tours = np.arange(1, len(times) + 1)  # [1, 2, ..., n]

        # Courbe des points
        plt.plot(tours, times, marker="o", linestyle="", label=f"{name} (données)", color=colors[i])

        # --- Droite de régression linéaire ---
        # polyfit degré 1 -> a (pente), b (ordonnée à l'origine)
        a, b = np.polyfit(tours, times, 1)
        y_fit = a * tours + b

        # Tracer la droite de régression
        plt.plot(tours, y_fit, linestyle="--", label=f"{name} (régression)", color=colors[i+1])
        i += 2

    plt.xlabel("Numéro du tour")
    plt.ylabel("Temps moyen utilisé (s)")
    # plt.title("Évolution du temps moyen par tour avec droite de régression")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

    # 2) Temps moyen global par agent (inchangé)
    # plt.figure()
    # labels = []
    # avgs = []
    # for key, times in times_per_player.items():
    #     if times:
    #         labels.append(player_names[key])
    #         avgs.append(sum(times) / len(times))

    # if labels:
    #     plt.bar(labels, avgs)#, color=["forestgreen", "mediumvioletred"])
    #     plt.ylabel("Temps moyen par tour (s)")
    #     # plt.title("Temps moyen par tour par agent")
    #     plt.tight_layout()
    #     plt.show()



if __name__ == "__main__":
    # agent_names = ["Agent3-1", "Agent3-2", "Agent3-2"]#, "Agent3", "Agent3_noPrune"]
    agent_names = ["Agent2", "Agent3S", "Agent3L"]
    json_paths = [f"__REC__{name}.json" for name in agent_names]

    all_times = {}
    all_names = {}

    for name in agent_names: #zip(agent_names, json_paths):
        paths = sorted(glob.glob(f"__REC__{name}-*.json"))

        if not paths:
            print(f"Aucun fichier trouvé pour {name}, on passe.")
            continue
        
        player_names, times_per_player = compute_move_times_max(paths, name)
        all_times |= times_per_player
        all_names |= player_names

    print_average_times(all_names, all_times)
    plot_times(all_names, all_times)

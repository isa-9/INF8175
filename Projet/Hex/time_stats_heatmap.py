import os, re, json, glob
from collections import defaultdict
from math import comb
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl


# ---------- Utilitaires ----------

def normalize_player_name(raw_name: str) -> str:
    """
    Normalise le nom d'un joueur :
      my_player_1 -> my_player
      minimax_2graph_2 -> minimax_2graph
      Agent3 -> Agent3 (inchangé)
    """
    if "_" in raw_name:
        base, last = raw_name.rsplit("_", 1)
        if last.isdigit():
            return base
    return raw_name


def parse_config_from_filename(path: str):
    """
    Extrait (max_level, branching_factor, game_index)
    à partir d'un nom __REC__partieX.Y-Z.json
    """
    fname = os.path.basename(path)
    m = re.match(r"__REC__partie(\d+)\.(\d+)-(\d+)\.json$", fname)
    if not m:
        raise ValueError(f"Nom de fichier invalide pour les paramètres: {fname}")
    max_level = int(m.group(1))
    branching_factor = int(m.group(2))
    game_index = int(m.group(3))
    return max_level, branching_factor, game_index


def compute_times_per_agent(steps):
    """
    À partir de la liste des steps d'une partie, calcule
    les temps utilisés à chaque coup pour chaque joueur (nom normalisé).

    Retourne:
      times: {agent_name -> [t1, t2, ...]}
      id_to_name: {player_id_str -> agent_name_normalisé}
    """
    # id -> nom normalisé
    id_to_name = {}
    for p in steps[0]["players"]:
        pid = str(p["id"])
        id_to_name[pid] = normalize_player_name(p["name"])

    times = defaultdict(list)

    # Chaque step correspond à un coup joué par prev_step["next_player"]
    for i in range(1, len(steps)):
        prev_step = steps[i - 1]
        cur_step = steps[i]

        pid = str(prev_step["next_player"]["id"])

        if "remaining_time" not in prev_step or "remaining_time" not in cur_step:
            continue
        if pid not in prev_step["remaining_time"] or pid not in cur_step["remaining_time"]:
            continue

        prev_rt = float(prev_step["remaining_time"][pid])
        cur_rt = float(cur_step["remaining_time"][pid])
        dt = prev_rt - cur_rt
        if dt < 0:
            dt = 0.0  # sécurité

        name = id_to_name.get(pid, f"id_{pid}")
        times[name].append(dt)

    return times, id_to_name


def get_winner_names(data, id_to_name):
    """
    Essaie de déterminer le(s) gagnant(s) de la partie.
    - D'abord via data["final_summary"]["winner"] si présent
    - Sinon via le champ "scores" du dernier step
    Retourne une liste de noms normalisés.
    """
    winners = []

    summary = data.get("final_summary")
    if isinstance(summary, dict) and "winner" in summary:
        w = summary["winner"]
        if isinstance(w, list):
            for wid in w:
                winners.append(id_to_name.get(str(wid)))
        else:
            winners.append(id_to_name.get(str(w)))

    # Fallback si pas de final_summary exploitable
    if not winners:
        steps = data.get("steps", [])
        if steps:
            scores = steps[-1].get("scores", {})
            if scores:
                max_score = max(scores.values())
                winner_ids = [k for k, v in scores.items() if v == max_score]
                if len(winner_ids) == 1:
                    winners = [id_to_name.get(str(winner_ids[0]))]

    winners = [w for w in winners if w is not None]
    return winners


# ---------- Agrégation des stats ----------

def collect_stats1(pattern="__REC__partie*.json"):
    """
    Parcourt tous les fichiers qui matchent pattern et
    agrège des statistiques par (agent, max_level, branching_factor).

    Retourne une liste de "records" de la forme :
      {
        "agent": str,
        "max_level": int,
        "branching_factor": int,
        "games": int,
        "wins": int,
        "winrate": float,
        "avg_time_per_move": float
      }
    """
    stats = defaultdict(lambda: {"games": 0, "wins": 0,
                                 "total_time": 0.0, "total_moves": 0})

    files = sorted(glob.glob(pattern))

    for path in files:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        steps = data.get("steps", [])
        if len(steps) < 2:
            continue  # partie trop courte / invalide

        try:
            max_level, branching_factor, game_idx = parse_config_from_filename(path)
        except ValueError:
            # on ignore les fichiers qui ne respectent pas la convention
            continue

        times_by_agent, id_to_name = compute_times_per_agent(steps)
        winners = get_winner_names(data, id_to_name)

        # Temps / nombre de coups
        for agent, times in times_by_agent.items():
            key = (agent, max_level, branching_factor)
            stats[key]["games"] += 1
            stats[key]["total_time"] += sum(times)
            stats[key]["total_moves"] += len(times)

        # Victoires
        for winner_name in winners:
            if winner_name in times_by_agent:
                key = (winner_name, max_level, branching_factor)
                stats[key]["wins"] += 1

    # Conversion en liste de dictionnaires
    records = []
    for (agent, max_level, branching_factor), s in stats.items():
        games = s["games"]
        wins = s["wins"]
        total_time = s["total_time"]
        total_moves = s["total_moves"]

        winrate = wins / games if games > 0 else np.nan
        avg_time = total_time / total_moves if total_moves > 0 else np.nan

        records.append({
            "agent": agent,
            "max_level": max_level,
            "branching_factor": branching_factor,
            "games": games,
            "wins": wins,
            "winrate": winrate,
            "avg_time_per_move": avg_time,
        })

    return records

def collect_stats(pattern="__REC__partie*.json"):
    """
    Agrège des stats par (agent, max_level, branching_factor), dont :
      - winrate
      - avg_time_per_move
      - avg_winner_moves : nb moyen de coups joués par l'agent quand il gagne
    """
    stats = defaultdict(lambda: {
        "games": 0,
        "wins": 0,
        "total_time": 0.0,
        "total_moves": 0,
        "total_winner_moves": 0,
    })

    files = sorted(glob.glob(pattern))

    for path in files:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        steps = data.get("steps", [])
        if len(steps) < 2:
            continue

        try:
            max_level, branching_factor, game_idx = parse_config_from_filename(path)
        except ValueError:
            continue

        times_by_agent, id_to_name = compute_times_per_agent(steps)
        winners = get_winner_names(data, id_to_name)

        # temps / nb de coups
        for agent, times in times_by_agent.items():
            key = (agent, max_level, branching_factor)
            stats[key]["games"] += 1
            stats[key]["total_time"] += sum(times)
            stats[key]["total_moves"] += len(times)

        # victoires + nb de coups du gagnant
        for winner_name in winners:
            if winner_name in times_by_agent:
                key = (winner_name, max_level, branching_factor)
                stats[key]["wins"] += 1
                stats[key]["total_winner_moves"] += len(times_by_agent[winner_name])

    records = []
    for (agent, max_level, branching_factor), s in stats.items():
        games = s["games"]
        wins = s["wins"]
        total_time = s["total_time"]
        total_moves = s["total_moves"]
        total_winner_moves = s["total_winner_moves"]

        winrate = wins / games if games > 0 else np.nan
        avg_time = total_time / total_moves if total_moves > 0 else np.nan
        avg_winner_moves = total_winner_moves / wins if wins > 0 else np.nan

        records.append({
            "agent": agent,
            "max_level": max_level,
            "branching_factor": branching_factor,
            "games": games,
            "wins": wins,
            "winrate": winrate,
            "avg_time_per_move": avg_time,
            "avg_winner_moves": avg_winner_moves,
        })

    return records


# ---------- Heatmap ----------
names_dict = {
    "my_player": "agent 3",
    "minimax_2graph": "agent 2"
}


def plot_heatmap(records, agent_name, metric="winrate",
                 max_levels=None, branching_factors=None):
    """
    Affiche une heatmap max_level x branching_factor pour un agent donné.

    - records : liste de dicts (sortie de collect_stats)
    - agent_name : nom normalisé de l'agent (ex: "my_player")
    - metric : "winrate" ou "avg_time_per_move"
    - max_levels / branching_factors : listes explicites des valeurs à afficher.
      Si None, elles sont déduites des records de cet agent.
    """
    data = [r for r in records if r["agent"] == agent_name]
    if not data:
        raise ValueError(f"Aucune donnée pour l'agent {agent_name}")

    # Si on ne les fournit pas, on ne montre que ce qui existe
    if max_levels is None:
        max_levels = sorted({r["max_level"] for r in data})
    if branching_factors is None:
        branching_factors = sorted({r["branching_factor"] for r in data})

    # Matrice remplie avec NaN au départ
    mat = np.full((len(max_levels), len(branching_factors)), np.nan)

    # Remplir avec les valeurs dispo
    for r in data:
        if r["max_level"] in max_levels and r["branching_factor"] in branching_factors:
            i = max_levels.index(r["max_level"])
            j = branching_factors.index(r["branching_factor"])
            mat[i, j] = r[metric]

    # Masquer les NaN pour le colormap
    masked = np.ma.masked_invalid(mat)

    fig, ax = plt.subplots()
    cmap = mpl.colormaps["PiYG"] if metric == "winrate" else "Wistia"
    im = ax.imshow(masked, origin="lower", aspect="auto", cmap=cmap)

    # Axes
    ax.set_xticks(np.arange(len(branching_factors)))
    ax.set_xticklabels(branching_factors)
    ax.set_yticks(np.arange(len(max_levels)))
    ax.set_yticklabels(max_levels)

    ax.set_xlabel("Facteur de branchement")
    ax.set_ylabel("Profondeur maximale")

    if metric == "winrate":
        title = f"Ratio de victoires de l'{names_dict[agent_name]}"
        cbar_label = "Taux de victoire"
    elif metric == "avg_time_per_move":
        title = f"Temps moyen par coup de l'{names_dict[agent_name]}"
        cbar_label = "Temps moyen (s)"
    else:
        title = f"{metric} de {names_dict[agent_name]}"
        cbar_label = metric

    # ax.set_title(title)
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label(cbar_label)

    # Texte dans les cases
    for i in range(len(max_levels)):
        for j in range(len(branching_factors)):
            val = mat[i, j]
            if np.isnan(val):
                # Case non testée / impossible (3.10, 3.14, etc.)
                ax.text(j, i, "x", ha="center", va="center")
            else:
                if metric == "winrate":
                    text = f"{val:.2f}"
                else:
                    text = f"{val:.1f}"
                ax.text(j, i, text, ha="center", va="center")

    fig.tight_layout()
    plt.show()

def plot_winner_moves_heatmap(records,
                              max_levels=None,
                              branching_factors=None,
                              winner_short_names=None):
    """
    Heatmap du nombre moyen de coups pour gagner,
    en fusionnant les agents pour chaque configuration.

    - Pour chaque (max_level, branching_factor), on cherche l'agent qui a des wins
      (dans ton cas il n'y en a qu'un), on prend avg_winner_moves et on note le gagnant.
    - Couleur = nb moyen de coups pour gagner.
    - Texte = initiale (ou alias) du gagnant + nb de coups.

    winner_short_names : dict optionnel pour mapper
        "my_player" -> "M", "minimax_2graph" -> "G"
    """
    # Construire une map (max_level, bf) -> meilleur agent
    config_map = {}  # (max_level, bf) -> dict(agent, wins, avg_moves)

    for r in records:
        if r["wins"] <= 0 or np.isnan(r["avg_winner_moves"]):
            continue

        key = (r["max_level"], r["branching_factor"])
        cur = config_map.get(key)
        if cur is None or r["wins"] > cur["wins"]:
            config_map[key] = {
                "agent": r["agent"],
                "wins": r["wins"],
                "avg_moves": r["avg_winner_moves"],
            }

    if not config_map:
        raise ValueError("Aucune config avec des victoires trouvée.")

    if max_levels is None:
        max_levels = sorted({k[0] for k in config_map.keys()})
    if branching_factors is None:
        branching_factors = sorted({k[1] for k in config_map.keys()})

    mat = np.full((len(max_levels), len(branching_factors)), np.nan)
    winners_mat = [["" for _ in branching_factors] for _ in max_levels]

    for (lvl, bf), info in config_map.items():
        if lvl in max_levels and bf in branching_factors:
            i = max_levels.index(lvl)
            j = branching_factors.index(bf)
            mat[i, j] = info["avg_moves"]
            winners_mat[i][j] = info["agent"]

    masked = np.ma.masked_invalid(mat)

    fig, ax = plt.subplots()
    im = ax.imshow(masked, origin="lower", aspect="auto", cmap="Wistia")

    ax.set_xticks(np.arange(len(branching_factors)))
    ax.set_xticklabels(branching_factors)
    ax.set_yticks(np.arange(len(max_levels)))
    ax.set_yticklabels(max_levels)

    ax.set_xlabel("Facteur de branchement")
    ax.set_ylabel("Profondeur maximale")
    # ax.set_title("Nombre moyen de coups pour gagner (par configuration)")

    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Coups pour gagner")

    # petit mapping pour les labels de gagnant
    if winner_short_names is None:
        winner_short_names = {}

    for i, lvl in enumerate(max_levels):
        for j, bf in enumerate(branching_factors):
            val = mat[i, j]
            if np.isnan(val):
                ax.text(j, i, "×", ha="center", va="center")
            else:
                agent = winners_mat[i][j]
                short = winner_short_names.get(agent, agent[0].upper())
                text = f"{short}\n{val:.1f}"
                ax.text(j, i, text, ha="center", va="center")

    fig.tight_layout()
    plt.show()


def analyze_final_match_series(pattern="__REC__partieF*.json"):
    """
    Analyse les parties finales __REC__partieF1.json ... F5.json.

    Retourne:
      - games: liste de dicts (une entrée par partie)
      - summary: dict par agent avec stats globales
    """

    # Trier par numéro F1, F2, ..., F5
    files = sorted(
        glob.glob(pattern),
        key=lambda p: int(re.search(r"partieF(\d+)\.json", p).group(1))
    )

    games = []  # détails par partie
    summary = defaultdict(lambda: {
        "games": 0,
        "wins": 0,
        "total_time": 0.0,
        "total_moves": 0,
        "total_moves_when_win": 0,
    })

    for path in files:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        steps = data.get("steps", [])
        if len(steps) < 2:
            continue

        # Qui joue en premier ?
        first_player_name = None
        if "next_player" in steps[0]:
            first_id = str(steps[0]["next_player"]["id"])
            # reconstruire la map id -> nom normalisé
            id_to_name = {}
            for p in steps[0]["players"]:
                pid = str(p["id"])
                id_to_name[pid] = normalize_player_name(p["name"])
            first_player_name = id_to_name.get(first_id)

        # Temps par coup pour chaque agent
        times_by_agent, id_to_name = compute_times_per_agent(steps)

        # Gagnant(s)
        winners = get_winner_names(data, id_to_name)
        winner_name = winners[0] if winners else None

        num_moves = len(steps) - 1  # chaque step après le premier = un coup

        # Temps moyen par coup dans cette partie
        avg_time_per_agent = {
            agent: (np.mean(times) if len(times) > 0 else np.nan)
            for agent, times in times_by_agent.items()
        }

        # Enregistrer les stats globales
        for agent, times in times_by_agent.items():
            s = summary[agent]
            s["games"] += 1
            s["total_time"] += sum(times)
            s["total_moves"] += len(times)

        if winner_name in times_by_agent:
            s = summary[winner_name]
            s["wins"] += 1
            s["total_moves_when_win"] += len(times_by_agent[winner_name])

        games.append({
            "file": path,
            "first_player": first_player_name,
            "winner": winner_name,
            "num_moves": num_moves,
            "avg_time_per_agent": avg_time_per_agent,
        })

    # Calculer les moyennes finales
    for agent, s in summary.items():
        if s["total_moves"] > 0:
            s["avg_time_per_move"] = s["total_time"] / s["total_moves"]
        else:
            s["avg_time_per_move"] = np.nan

        if s["games"] > 0:
            s["winrate"] = s["wins"] / s["games"]
        else:
            s["winrate"] = np.nan

        if s["wins"] > 0:
            s["avg_moves_when_win"] = s["total_moves_when_win"] / s["wins"]
        else:
            s["avg_moves_when_win"] = np.nan

    return games, summary


def print_final_match_report(games, summary):
    print("=== Détails par partie ===")
    for idx, g in enumerate(games, start=1):
        print(f"Partie {idx} ({g['file']}):")
        print(f"  Premier joueur : {g['first_player']}")
        print(f"  Gagnant        : {g['winner']}")
        print(f"  Nombre de coups: {g['num_moves']}")
        for agent, t in g["avg_time_per_agent"].items():
            print(f"    Temps moyen de {agent} : {t:.3f} s/coup")
        print()

    print("\n=== Résumé par agent ===")
    for agent, s in summary.items():
        print(f"Agent {agent}:")
        print(f"  Parties jouées          : {s['games']}")
        print(f"  Victoires               : {s['wins']}")
        print(f"  Taux de victoire        : {s['winrate']:.3f}")
        print(f"  Temps moyen par coup    : {s['avg_time_per_move']:.3f} s")
        print(f"  Coups moyens pour gagner: {s['avg_moves_when_win']:.1f}")
        # p-value "au moins wins victoires sur games"
        if s["games"] > 0 and s["wins"] > 0:
            pval = p_value_at_least_k_successes(s["wins"], s["games"], p=0.5)
            print(f"  p-val (X >= {s['wins']} sur {s['games']}, p=0.5) ~ {pval:.3f}")
        print()


def p_value_at_least_k_successes(k, n, p=0.5):
    """
    P(X >= k) pour X ~ Binomial(n, p).
    Utile si tu veux commenter "quelle est la proba d'observer
    au moins k victoires sur n parties si les agents étaient
    de force égale (p = 0.5)".
    """
    return sum(comb(n, i) * (p ** i) * ((1 - p) ** (n - i)) for i in range(k, n + 1))


if __name__ == "__main__":
    games, summary = analyze_final_match_series("__REC__partieF*.json")
    print_final_match_report(games, summary)
    
    # records = collect_stats("__REC__partie*.json")

    # all_max_levels = [1, 2, 3]
    # all_bfs = [5, 7, 10, 14]

    # # Pour ton agent my_player
    # plot_heatmap(
    #     records,
    #     agent_name="minimax_2graph",
    #     metric="winrate",
    #     max_levels=all_max_levels,
    #     branching_factors=all_bfs,
    # )
    
    # plot_heatmap(
    #     records,
    #     agent_name="minimax_2graph",
    #     metric="avg_time_per_move",
    #     max_levels=all_max_levels,
    #     branching_factors=all_bfs,
    # )

    # plot_heatmap(
    #     records,
    #     agent_name="my_player",
    #     metric="avg_time_per_move",
    #     max_levels=all_max_levels,
    #     branching_factors=all_bfs,
    # )

    # winner_short = {
    #     "my_player": "M",
    #     "minimax_2graph": "G",
    # }

    # plot_winner_moves_heatmap(
    #     records,
    #     max_levels=all_max_levels,
    #     branching_factors=all_bfs,
    #     winner_short_names=names_dict,
    # )

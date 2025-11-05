from collections import OrderedDict
from dataclasses import dataclass
from typing import Callable, List, Tuple
from dijkstar import Graph, find_path
from seahorse.game.action import Action
# from seahorse.game.game_state import GameState

from Hex.player_hex import PlayerHex
from board_hex import BoardHex
from game_state_hex import GameStateHex


@dataclass
class GameInfo:
    current_state: GameStateHex
    current_player: PlayerHex
    opponent_player: PlayerHex


def get_adjacents(current_state: GameStateHex, position):
    neighbours = current_state.get_neighbours(*position)
    opponent_piece_type = 'B' if current_state.next_player.get_piece_type() == 'R' else 'R'

    return [value for key,value in neighbours.items() if value[0] not in [opponent_piece_type, "OUTSIDE"]]# and key in ["bot_left", "bot_right", "right"]]


def add_border_edges(graph: Graph, current_state: GameStateHex, board: BoardHex):
    grid_data = board.get_grid()

    # Note: player1 is red, player2 is blue
    player1, player2 = current_state.players[0].id, current_state.players[1].id
    if player1 == current_state.next_player.get_id(): # Current player is red
        for i in range(board.dimensions[0]):
            # si la case est libre ou de notre couleur, on ajoute une arête entre le noeud start et cette case
            if grid_data[0][i] == " ":
                graph.add_edge("start", (0, i), 1)
            elif len(grid_data[0][1]) > 1 and grid_data[0][i][1] == 'R':
                graph.add_edge("start", (0, i), 0)
            
            if grid_data[-1][i] == " ":
                graph.add_edge((len(grid_data[i]) - 1, i), "end", 1)
            elif len(grid_data[-1][i]) > 1 and grid_data[-1][i][1] == 'R':
                graph.add_edge((len(grid_data[i]) - 1, i), "end", 0)
                
    else: # Current player is blue
        for i in range(board.dimensions[0]):
            # si la case est libre ou de notre couleur, on ajoute une arête entre le noeud start et cette case
            if grid_data[i][0] == " " :
                graph.add_edge("start", (i,0), 1)
            elif len(grid_data[i][0]) > 1 and grid_data[i][0][1] == 'B':
                graph.add_edge("start", (i,0), 0)

            if grid_data[i][-1] == " ":
                graph.add_edge((i, len(grid_data[i]) - 1), "end", 1)
            elif len(grid_data[i][-1]) > 1 and grid_data[i][-1][1] == 'B':
                graph.add_edge((i, len(grid_data[i]) - 1), "end", 0)

    

def create_graph(game_info: GameInfo) -> Graph:
    current_state = game_info.current_state
    graph = Graph(undirected=True)
    board: BoardHex = current_state.get_rep()
    grid_data = board.get_grid()

    # Create graph nodes and edges, faudrait que ce soit undirected graph
    for i in range(board.dimensions[0]):
        for j in range(board.dimensions[1]):
            current_tile = grid_data[i][j]
            if len(current_tile) > 1 and current_tile[1] != current_state.next_player.get_piece_type(): # if tile is occupied and the owner is the oponent
                # print(current_state.next_player.get_piece_type())
                # print(f"Current_tile occupied: ({i},{j})")
                continue

            for adj in get_adjacents(current_state, (i,j)):
                cost = 0
                if adj[0] == "EMPTY": # We have to put a piece in adj to connect
                    cost += 1
                if current_tile == " ": # We have to put a piece in current_tile to connect
                    cost += 1
                graph.add_edge((i,j), adj[1], cost)

    # Add virtual start and end nodes
    add_border_edges(graph, current_state, board)

    return graph

# todo maybe change params (add branching factor)
def dijkstra(current_state: GameStateHex, branching_factor: int, normalizing_function: Callable[[int], float]) -> list[Tuple[Action, int]]:
    # print("allo")

    game_info = GameInfo(
        current_state,
        current_state.get_next_player(), 
        current_state.compute_next_player()
    )

    best_actions = []
    graph = create_graph(game_info)
    # print(graph)

    actions = OrderedDict()

    for action in current_state.get_possible_light_actions():
        # print(action)
        try:
            cost_to_start = find_path(graph, "start", action.data['position']).total_cost
            cost_to_end = find_path(graph, action.data['position'], "end").total_cost
            # if cost_to_end + cost_to_start - 1 == 1:
            #     print(f"Final action found!: {action.data['position']}")

            # -1 to not count the cost of the action itself twice
            normalized_score = normalizing_function(cost_to_start + cost_to_end - 1) 
            actions[action.get_heavy_action(current_state)] = normalized_score
        except Exception as e:
            print(f"Exception caught for action {action.data['position']}. Action skipped.", e)

    # choisir les x meilleurs
    sorted_actions = sorted(actions.items(), key=lambda item: item[1], reverse=True)
    for i in range(min(branching_factor, len(sorted_actions))):
        best_actions.append(sorted_actions[i])
    
    return best_actions
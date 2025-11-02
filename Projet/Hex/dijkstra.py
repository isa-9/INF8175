from collections import OrderedDict
from typing import List
from dijkstar import Graph, find_path
from seahorse.game.action import Action
# from seahorse.game.game_state import GameState

from board_hex import BoardHex
from game_state_hex import GameStateHex

def get_adjacents(current_state: GameStateHex, position):
    neighbours = current_state.get_neighbours(*position)
    # for key,value in neighbours.items():
        # if value[0] != current_state.next_player.get_piece_type():

    return [value[1] for _,value in neighbours.items() if value[0] not in [current_state.next_player.get_piece_type(), "OUTSIDE"] ]


def add_border_edges(graph: Graph, current_state: GameStateHex, board: BoardHex):
    grid_data = board.get_grid()

    # Note: player1 is red, player2 is blue
    player1, player2 = current_state.players[0].id, current_state.players[1].id
    if player1 == current_state.next_player.get_id(): # Current player is red
        for i in range(board.dimensions[0]):
            # si la case est libre ou de notre couleur, on ajoute une arête entre le noeud start et cette case
            if grid_data[0][i] in [" ", current_state.next_player.get_piece_type()]:
                graph.add_edge("start", (i,0), 0)
            if grid_data[-1][i] in [" ", current_state.next_player.get_piece_type()]:
                graph.add_edge((i, len(grid_data[i]) - 1), "end", 0)
                
    else: # Current player is blue
        for i in range(board.dimensions[0]):
            # si la case est libre ou de notre couleur, on ajoute une arête entre le noeud start et cette case
            if grid_data[i][0] in [" ", current_state.next_player.get_piece_type()]:
                graph.add_edge("start", (i,0), 0)
            if grid_data[i][-1] in [" ", current_state.next_player.get_piece_type()]:
                graph.add_edge((i, len(grid_data[i]) - 1), "end", 0)

    

def create_graph(current_state: GameStateHex) -> Graph:
    graph = Graph()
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
                cost = 1 if current_tile == " " else 0 # 0 if already our piece
                graph.add_edge((i,j), adj, cost)

    # Add virtual start and end nodes
    add_border_edges(graph, current_state, board)

    return graph

# todo maybe change params (add branching factor)
def dijkstra(current_state: GameStateHex) -> list[Action]:
    print("allo")

    best_actions = []
    graph = create_graph(current_state)
    # print(graph)

    actions = OrderedDict()

    for action in current_state.get_possible_light_actions():
        # print(action)
        cost_to_start = find_path(graph, "start", action.data['position']).total_cost
        cost_to_end = find_path(graph, action.data['position'], "end").total_cost
        actions[action.get_heavy_action(current_state)] = cost_to_start + cost_to_end

    # choisir les x meilleurs
    sorted_actions = sorted(actions.items(), key=lambda item: item[1])
    for i in range(min(14, len(sorted_actions))):
        best_actions.append(sorted_actions[i][0])
    
    return best_actions
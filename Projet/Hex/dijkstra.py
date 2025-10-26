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

def create_graph(current_state: GameStateHex) -> Graph:
    graph = Graph()
    board: BoardHex = current_state.get_rep()
    grid_data = board.get_grid()

    for i in board.dimensions[0]:
        for j in board.dimensions[1]:
            current_tile = grid_data[i][j]
            if len(current_tile) > 1 and current_tile[1] == current_state.next_player.get_piece_type():
                break

            for adj in get_adjacents(current_state, (i,j)):
                cost = 1 if current_tile == " " else 0 # 0 if already our piece
                graph.add_edge((i,j), adj, cost)

    


    for grid_data in current_state.get_rep().get_grid():
        if grid_data[]
        for neighbours in get_adjacents(current_state, )
        graph.add_edge(grid_data[])
    return 

# todo maybe change params (add branching factor)
def dijkstra(current_state: GameStateHex) -> list[Action]:
    
    return []
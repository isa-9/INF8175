from collections import OrderedDict
from dataclasses import dataclass
from typing import Callable, List, Tuple
from dijkstar import Graph, find_path
from seahorse.game.action import Action
from player_hex import PlayerHex
from board_hex import BoardHex
from game_state_hex import GameStateHex
from seahorse.game.light_action import LightAction


@dataclass
class GameInfo:
    current_state: GameStateHex
    current_player: PlayerHex
    opponent_player: PlayerHex

class DijkstraCalculator:
    _game_info: GameInfo

    def get_adjacents(self, position, player: PlayerHex):
        current_state = self._game_info.current_state
        neighbours = current_state.get_neighbours(*position)
        opponent_piece_type = 'B' if player.get_piece_type() == 'R' else 'R'

        return [value for key,value in neighbours.items() if value[0] not in [opponent_piece_type, "OUTSIDE"] and key in ["bot_left", "bot_right", "right"]]

    def get_neigbour_bridges(self, i:int ,j: int):
        board = self._game_info.current_state.get_rep()
        
        neighbours = {"top":(i-2, j+1), "top_left":(i-1,j-1), "top_right":(i-1, j+2), "bot_left":(i+1, j-2), "bot_right":(i+1, j+1), "bot":(i+2, j-1)}
        for k,v in neighbours.items():
            if v not in board.env.keys():
                if v[0] < 0 or v[1] < 0 or v[0] >= board.dimensions[0] or v[1] >= board.dimensions[1]:
                    neighbours[k] = ("OUTSIDE", neighbours[k])
                else:
                    neighbours[k] = ("EMPTY",neighbours[k])
            else:
                neighbours[k] = (board.env[neighbours[k]].get_type(),neighbours[k])
        return neighbours


    def get_adjacent_bridges(self, position, player: PlayerHex):
        current_state = self._game_info.current_state
        neighbour_bridges = self.get_neigbour_bridges(*position)
        opponent_piece_type = 'B' if player.get_piece_type() == 'R' else 'R'

        neighbours = current_state.get_neighbours(*position)
        required_tiles = {
            "top":       ("top_left", "top_right"), 
            "top_left":  ("left", "top_left"), 
            "top_right": ("top_right", "right"), 
            "bot_left":  ("left", "bot_left"), 
            "bot_right": ("right", "bot_right"), 
            "bot":       ("bot_left", "bot_right")
        }

        # Check if both of the required tiles for the template are empty
        possible_bridges = {
            key: bridge
            for key, bridge in neighbour_bridges.items()
            if all(
                neighbours[t][0] == "EMPTY"
                for t in required_tiles[key]
            )
        }
        # FIXME enlever keys et mettre values()
        return [value for key,value in possible_bridges.items() if value[0] not in [opponent_piece_type, "OUTSIDE"]]


    def add_border_edges(self, graph: Graph, board: BoardHex, player: PlayerHex):
        current_state = self._game_info.current_state
        grid_data = board.get_grid()
        dim = board.dimensions[0]

        # Note: player1 is red, player2 is blue
        player1, _ = current_state.players[0].id, current_state.players[1].id
        if player1 == player.get_id(): # Current player is red
            for i in range(dim):
                # si la case est libre ou de notre couleur, on ajoute une arête entre le noeud start et cette case
                if grid_data[0][i] == " ":
                    graph.add_edge("start", (0, i), 1)
                elif len(grid_data[0][i]) > 1 and grid_data[0][i][1] == 'R':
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


    def add_border_bridges(self, graph: Graph, board: BoardHex, player: PlayerHex):
        """Add edges from the border to the second row by a bridge template.

        Since we don't want our algorithm to think he's already connected
        to the border only by the bridge, the cost of it should always be
        more than 1 (the cost to put a tile in the border), but less than
        2 (the cost to not use the bridge)

        Args:
            graph (Graph): Graph to which we add the edges
            board (BoardHex): Current board
            player (PlayerHex): Player of the graph
        """

        current_state = self._game_info.current_state
        grid_data = board.get_grid()
        dim = board.dimensions[0]

        # Note: player1 is red, player2 is blue
        player1, _ = current_state.players[0].id, current_state.players[1].id
        if player1 == player.get_id(): # Current player is red
            for i in range(dim):
                # Check if both of the required tiles are empty
                is_bridge_possible = graph._data.get("start", {}).get((0, i), None) == 1 and graph._data.get("start", {}).get((0, i+1), None) == 1
                if is_bridge_possible:
                    if grid_data[1][i] == " ":
                        graph.add_edge("start", (1, i), 1.5)
                    elif len(grid_data[1][i]) > 1 and grid_data[1][i][1] == 'R':
                        graph.add_edge("start", (1, i), 1)
                
                # Check if both of the required tiles are empty
                is_bridge_possible = graph._data.get("end", {}).get((dim-1, i), None) == 1 and graph._data.get("end", {}).get((dim-1, i-1), None) == 1
                if is_bridge_possible:
                    if grid_data[-2][i] == " ":
                        graph.add_edge((dim - 2, i), "end", 1.5)
                    elif len(grid_data[-2][i]) > 1 and grid_data[-2][i][1] == 'R':
                        graph.add_edge((dim - 2, i), "end", 1)
                    
        else: # Current player is blue
            for i in range(dim):
                # Check if both of the required tiles are empty
                is_bridge_possible = graph._data.get("start", {}).get((i, 0), None) == 1 and graph._data.get("start", {}).get((i+1, 0), None) == 1
                if is_bridge_possible:
                    if grid_data[i][1] == " " :
                        graph.add_edge("start", (i,1), 1.5)
                    elif len(grid_data[i][1]) > 1 and grid_data[i][1][1] == 'B':
                        graph.add_edge("start", (i,1), 1)

                # Check if both of the required tiles are empty
                is_bridge_possible = graph._data.get("end", {}).get((i, dim-1), None) == 1 and graph._data.get("end", {}).get((i-1, dim-1), None) == 1
                if is_bridge_possible:
                    if grid_data[i][-2] == " ":
                        graph.add_edge((i, dim - 2), "end", 1.5)
                    elif len(grid_data[i][-2]) > 1 and grid_data[i][-2][1] == 'B':
                        graph.add_edge((i, dim - 2), "end", 1)


    def create_graph(self, player: PlayerHex) -> Graph:
        current_state = self._game_info.current_state
        graph = Graph(undirected=True)
        board: BoardHex = current_state.get_rep()
        grid_data = board.get_grid()

        # Create graph nodes and edges
        for i in range(board.dimensions[0]):
            for j in range(board.dimensions[1]):
                current_tile = grid_data[i][j]
                # if tile is occupied and the owner is the oponent, we skip it
                if len(current_tile) > 1 and current_tile[1] != player.get_piece_type():
                    # print(current_state.next_player.get_piece_type())
                    # print(f"Current_tile occupied: ({i},{j})")
                    continue

                # Add edges to adjacent tiles
                for adj in self.get_adjacents((i,j), player):
                    cost = 0
                    if adj[0] == "EMPTY": # We have to put a piece in adj to connect
                        cost += 1
                    # FIXME checker ce qui arrive si on enleve ca
                    if current_tile == " ": # We have to put a piece in current_tile to connect
                        cost += 1
                    graph.add_edge((i,j), adj[1], cost)

                # FIXME regrouper les bridges et adjacents en un for?
                for adj_bridge in self.get_adjacent_bridges((i,j), player):
                    n_empty_tiles = 0
                    if adj_bridge[0] == "EMPTY": # We have to put a piece in adj to connect
                        n_empty_tiles += 1
                    if current_tile == " ": # We have to put a piece in current_tile to connect
                        n_empty_tiles += 1

                    graph.add_edge((i,j), adj_bridge[1], n_empty_tiles)

        # Add virtual start and end nodes
        # FIXME regrouper les border edges et les border bridges en un seul?
        self.add_border_edges(graph, board, player)
        self.add_border_bridges(graph, board, player)

        return graph

    def calculate_cost(self, action: Action, player_graph: Graph):
        cost_to_start = find_path(player_graph, "start", action.data['position']).total_cost
        cost_to_end = find_path(player_graph, action.data['position'], "end").total_cost

        # on peut le laisser finalement, parce que de toute facon tlm a +1 et le cout est meme pas actually ce quon croit
        # -1 to not count the cost of the action itself twice
        return cost_to_start + cost_to_end - 1

    def choose_best_actions(self, current_player_actions: dict, opponent_player_actions: dict, branching_factor: int, normalizing_function) -> list[Tuple[Action, int]]:
        final_actions = OrderedDict()

        if branching_factor > 1:
            # trier les deux dictionnaires en fonction de leur cout et changer pour un ranking (0 pour le meilleur, n pour le pire)
            sorted_current_actions = sorted(current_player_actions.items(), key=lambda item: item[1])
            current_actions = OrderedDict()
            rank = -1 # pour commencer le ranking à 0
            last_cost = None
            for action, cost in sorted_current_actions:
                if cost != last_cost:
                    last_cost = cost
                    rank += 1
                current_actions[action] = rank

            sorted_opponent_actions = sorted(opponent_player_actions.items(), key=lambda item: item[1])
            opponent_actions = OrderedDict()
            rank = -1 # pour commencer le ranking à 0
            last_cost = None
            for action, cost in sorted_opponent_actions:
                if cost != last_cost:
                    last_cost = cost
                    rank += 1
                opponent_actions[action] = rank
        else:
            current_actions = current_player_actions
            opponent_actions = opponent_player_actions

        #  traverser les deux actions et cumuler leur ranking/distance pour ensuite trouver les meilleures actions (ranking/distance cumulé le plus bas)
        for action in current_actions.keys():
            # normaliser le score final
            final_score = normalizing_function(current_actions[action] + opponent_actions[action])
            final_actions[action] = final_score

        best_actions = []
        sorted_player_actions = sorted(final_actions.items(), key=lambda item: item[1], reverse=True)
        for i in range(min(branching_factor, len(sorted_player_actions))):
            heavy_action = (sorted_player_actions[i][0].get_heavy_action(self._game_info.current_state), sorted_player_actions[i][1])
            best_actions.append(heavy_action)
        
        # FIXME enlever plus tard, pour test
        # t_best_actions = []
        # t_sorted_player_actions = sorted(final_actions.items(), key=lambda item: item[1], reverse=True)
        # for i in range(min(branching_factor, len(t_sorted_player_actions))):
        #     t_action = (t_sorted_player_actions[i][0].data['position'], t_sorted_player_actions[i][1])
        #     t_best_actions.append(t_action)
        # print(f"les {branching_factor} best actions: {t_best_actions}")
        
        return best_actions

    def dijkstra(self, current_state: GameStateHex, branching_factor: int, normalizing_function: Callable[[int], float]) -> list[Tuple[Action, int]]:
        self._game_info = GameInfo(
            current_state,
            current_state.get_next_player(), 
            current_state.compute_next_player()
        )

        current_player_graph = self.create_graph(self._game_info.current_player)
        opponent_player_graph = self.create_graph(self._game_info.opponent_player)

        current_player_actions = OrderedDict()
        opponent_player_actions = OrderedDict()

        for action in current_state.get_possible_light_actions():
            try:
                current_player_cost = self.calculate_cost(action, current_player_graph)
                current_player_actions[action] = current_player_cost

                opponent_player_cost = self.calculate_cost(action, opponent_player_graph)
                opponent_player_actions[action] = opponent_player_cost
            except Exception as e:
                print(f"No path found for action {action.data['position']}. Action skipped.", e)                
                if action in current_player_actions:
                    current_player_actions.pop(action)

        # choisir les {branching_factor} meilleurs
        return self.choose_best_actions(current_player_actions, opponent_player_actions, branching_factor, normalizing_function)

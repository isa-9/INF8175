# Soumis par
# Jeanne   Provost   (2208532)
# Isabella Santacruz (2204379)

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

    def get_adjacents_tiles(self, position: Tuple[int, int], player: PlayerHex) -> List[Tuple[str, Tuple[int, int]]]:
        """
        Returns only the valid adjacent tiles (not occupied by opponent or outside) 
        in a specific direction so we don't create the edges two times.
        
        Args:
            position Tuple[int, int]: Position coordinates
            player (PlayerHex): Player instance
        Returns:
            List[Tuple[str, Tuple[int, int]]]: A list of tuples containing the piece type (R, B, EMPTY) and the position
        """
        current_state = self._game_info.current_state
        neighbours = current_state.get_neighbours(*position)
        opponent_piece_type = 'B' if player.get_piece_type() == 'R' else 'R'

        return [value for key, value in neighbours.items() if value[0] not in [opponent_piece_type, "OUTSIDE"] and key in ["bot_left", "bot_right", "right"]]

    def get_neigbour_bridges(self, i: int, j: int) -> dict[str, Tuple[str, Tuple[int, int]]]:
        """
        Returns the neighbor bridges of a position.
        
        Args:
            i, j (int): Position coordinates
        Returns:
            dict[str, Tuple[str, Tuple[int, int]]]: A dictionary containing the piece type (R, B, EMPTY) and the position for each bridge direction
        """
        board = self._game_info.current_state.get_rep()
        
        neighbours = {"bot_left":(i+1, j-2), "bot_right":(i+1, j+1), "bot":(i+2, j-1)}
        for k, v in neighbours.items():
            if v not in board.env.keys():
                if v[0] < 0 or v[1] < 0 or v[0] >= board.dimensions[0] or v[1] >= board.dimensions[1]:
                    neighbours[k] = ("OUTSIDE", neighbours[k])
                else:
                    neighbours[k] = ("EMPTY",neighbours[k])
            else:
                neighbours[k] = (board.env[neighbours[k]].get_type(), neighbours[k])
        return neighbours


    def get_adjacent_bridges(self, position: Tuple[int, int], player: PlayerHex):
        """
        Returns only the valid adjacent tiles forming the bridges (not occupied by opponent or outside) 
        in a specific direction so we don't create the edges two times.
        
        Args:
            position Tuple[int, int]: Position coordinates
            player (PlayerHex): Player instance
        Returns:
            List[Tuple[str, Tuple[int, int]]]: A list of tuples containing the piece type (R, B, EMPTY) and the position
        """
        current_state = self._game_info.current_state
        neighbour_bridges = self.get_neigbour_bridges(*position)
        opponent_piece_type = 'B' if player.get_piece_type() == 'R' else 'R'

        neighbours = current_state.get_neighbours(*position)
        required_tiles = {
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
        return [value for value in possible_bridges.values() if value[0] not in [opponent_piece_type, "OUTSIDE"]]


    def add_border_edges(self, graph: Graph, board: BoardHex, player: PlayerHex):
        """
        Add edges from the border to the start and end nodes.

        Args:
            graph (Graph): Graph to which we add the edges
            board (BoardHex): Current board
            player (PlayerHex): Player of the graph
        """
        current_state = self._game_info.current_state
        grid_data = board.get_grid()
        dim = board.dimensions[0]

        if current_state.players[0].id == player.get_id(): # Current player is red
            for i in range(dim):
                # If the tile is free or our color, we add an edge between the start node and this tile
                if grid_data[0][i] == " ":
                    graph.add_edge("start", (0, i), 1)
                elif len(grid_data[0][i]) > 1 and grid_data[0][i][1] == 'R':
                    graph.add_edge("start", (0, i), 0)

                # If the tile is free or our color, we add an edge between the end node and this tile
                if grid_data[-1][i] == " ":
                    graph.add_edge((len(grid_data[i]) - 1, i), "end", 1)
                elif len(grid_data[-1][i]) > 1 and grid_data[-1][i][1] == 'R':
                    graph.add_edge((len(grid_data[i]) - 1, i), "end", 0)
                    
        else: # Current player is blue
            for i in range(board.dimensions[0]):
                # If the tile is free or our color, we add an edge between the start node and this tile
                if grid_data[i][0] == " " :
                    graph.add_edge("start", (i, 0), 1)
                elif len(grid_data[i][0]) > 1 and grid_data[i][0][1] == 'B':
                    graph.add_edge("start", (i, 0), 0)

                # If the tile is free or our color, we add an edge between the end node and this tile
                if grid_data[i][-1] == " ":
                    graph.add_edge((i, len(grid_data[i]) - 1), "end", 1)
                elif len(grid_data[i][-1]) > 1 and grid_data[i][-1][1] == 'B':
                    graph.add_edge((i, len(grid_data[i]) - 1), "end", 0)


    def add_border_bridges(self, graph: Graph, board: BoardHex, player: PlayerHex):
        """
        Add edges from the border to the second row by a bridge template.

        Since we don't want our agent to think it's already connected
        to the border only by the bridge, the cost of it should always be
        more than 1 (the cost to put a tile in the border), but less than
        2 (the cost to not use the bridge).

        Args:
            graph (Graph): Graph to which we add the edges
            board (BoardHex): Current board
            player (PlayerHex): Player of the graph
        """
        current_state = self._game_info.current_state
        grid_data = board.get_grid()
        dim = board.dimensions[0]

        if current_state.players[0].id == player.get_id(): # Current player is red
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
        """
        Create graph for the given player.

        Args:
            player (PlayerHex): Player of the graph
        """
        current_state = self._game_info.current_state
        graph = Graph(undirected=True)
        board: BoardHex = current_state.get_rep()
        grid_data = board.get_grid()

        # Create graph nodes and edges
        for i in range(board.dimensions[0]):
            for j in range(board.dimensions[1]):
                current_tile = grid_data[i][j]
                # If tile is occupied and the owner is the oponent, we skip it
                if len(current_tile) > 1 and current_tile[1] != player.get_piece_type():
                    continue

                # Add edges to adjacent tiles
                adjacent_tiles_and_bridges = self.get_adjacents_tiles((i,j), player) + self.get_adjacent_bridges((i,j), player)
                for adj in adjacent_tiles_and_bridges:
                    cost = 0
                    if adj[0] == "EMPTY": # We have to put a piece in adj to connect
                        cost += 1
                    if current_tile == " ": # We have to put a piece in current_tile to connect
                        cost += 1
                    graph.add_edge((i,j), adj[1], cost)

        # Add virtual start and end nodes
        self.add_border_edges(graph, board, player)
        self.add_border_bridges(graph, board, player)

        return graph

    def calculate_cost(self, action: Action, player_graph: Graph):
        """
        Calculate the cost of an action for the given player by finding the shortest path
        from the start node to the end node that goes through the action's position.

        Args:
            action (Action): Action to calculate the cost for
            player_graph (Graph): Graph of the player
        """
        cost_to_start = find_path(player_graph, "start", action.data['position']).total_cost
        cost_to_end = find_path(player_graph, action.data['position'], "end").total_cost

        # -1 to not count the cost of the action itself twice
        return cost_to_start + cost_to_end - 1

    def choose_best_actions(self, current_player_actions: dict, opponent_player_actions: dict, branching_factor: int, normalizing_function: Callable[[int], float]) -> list[Tuple[Action, int]]:
        """
        Choose best actions based on the costs for both players.

        Args:
            current_player_actions (dict): Dictionary of actions and their costs for the current player
            opponent_player_actions (dict): Dictionary of actions and their costs for the opponent player
            branching_factor (int): Number of best actions to choose
            normalizing_function (Callable[[int], float]): Function to normalize the final scores
        Returns:
            list[Tuple[Action, int]]: A list of tuples containing the best actions and their scores
        """
        final_actions = OrderedDict()

        if branching_factor > 1:
            # Sort the dictionaries based on their cost and change to a ranking (0 for the best, n for the worst)
            sorted_current_actions = sorted(current_player_actions.items(), key=lambda item: item[1])
            current_actions = OrderedDict()
            rank = -1 # So we start the ranking at 0
            last_cost = None
            for action, cost in sorted_current_actions:
                if cost != last_cost:
                    last_cost = cost
                    rank += 1
                current_actions[action] = rank

            sorted_opponent_actions = sorted(opponent_player_actions.items(), key=lambda item: item[1])
            opponent_actions = OrderedDict()
            rank = -1 # So we start the ranking at 0
            last_cost = None
            for action, cost in sorted_opponent_actions:
                if cost != last_cost:
                    last_cost = cost
                    rank += 1
                opponent_actions[action] = rank
        else:
            current_actions = current_player_actions
            opponent_actions = opponent_player_actions

        # Combine the ranks/cost of both players
        for action in current_actions.keys():
            # Normalize the final score
            final_score = normalizing_function(current_actions[action] + opponent_actions[action])
            final_actions[action] = final_score

        # Choose the best {branching_factor} actions based on the final combined score (the highest score is the best)
        best_actions = []
        sorted_player_actions = sorted(final_actions.items(), key=lambda item: item[1], reverse=True)
        for i in range(min(branching_factor, len(sorted_player_actions))):
            heavy_action = (sorted_player_actions[i][0].get_heavy_action(self._game_info.current_state), sorted_player_actions[i][1])
            best_actions.append(heavy_action)
        
        return best_actions

    def dijkstra(self, current_state: GameStateHex, branching_factor: int, normalizing_function: Callable[[int], float]) -> list[Tuple[Action, int]]:
        """
        Choose the best actions for the player using Dijkstra's algorithm.

        Args:
            current_state (GameStateHex): Current game state
            branching_factor (int): Number of best actions to choose
            normalizing_function: Function to normalize the final scores
        Returns:
            list[Tuple[Action, int]]: A list of tuples containing the best actions and their scores
        """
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

        # choose the best {branching_factor} actions
        return self.choose_best_actions(current_player_actions, opponent_player_actions, branching_factor, normalizing_function)

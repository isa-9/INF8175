from collections import OrderedDict
from dataclasses import dataclass
from typing import Callable, List, Tuple
from dijkstar import Graph, find_path
from seahorse.game.action import Action
from player_hex import PlayerHex
from board_hex import BoardHex
from game_state_hex import GameStateHex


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

        return [value for key,value in neighbours.items() if value[0] not in [opponent_piece_type, "OUTSIDE"]]# and key in ["bot_left", "bot_right", "right"]]


    def add_border_edges(self, graph: Graph, board: BoardHex, player: PlayerHex):
        current_state = self._game_info.current_state
        grid_data = board.get_grid()

        # Note: player1 is red, player2 is blue
        player1, player2 = current_state.players[0].id, current_state.players[1].id
        if player1 == player.get_id(): # Current player is red
            for i in range(board.dimensions[0]):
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

        

    def create_graph(self, player: PlayerHex) -> Graph:
        current_state = self._game_info.current_state
        graph = Graph(undirected=True)
        board: BoardHex = current_state.get_rep()
        grid_data = board.get_grid()

        # Create graph nodes and edges, faudrait que ce soit undirected graph
        for i in range(board.dimensions[0]):
            for j in range(board.dimensions[1]):
                current_tile = grid_data[i][j]
                if len(current_tile) > 1 and current_tile[1] != player.get_piece_type(): # if tile is occupied and the owner is the oponent
                    # print(current_state.next_player.get_piece_type())
                    # print(f"Current_tile occupied: ({i},{j})")
                    continue

                for adj in self.get_adjacents((i,j), player):
                    cost = 0
                    if adj[0] == "EMPTY": # We have to put a piece in adj to connect
                        cost += 1
                    if current_tile == " ": # We have to put a piece in current_tile to connect
                        cost += 1
                    graph.add_edge((i,j), adj[1], cost)

        # Add virtual start and end nodes
        self.add_border_edges(graph, board, player)

        return graph

    def calculate_cost(self, action: Action, player_graph: Graph):
        cost_to_start = find_path(player_graph, "start", action.data['position']).total_cost
        cost_to_end = find_path(player_graph, action.data['position'], "end").total_cost

        # -1 to not count the cost of the action itself twice
        return cost_to_start + cost_to_end - 1
    
    def choose_best_actions(self, current_player_actions: dict, opponent_player_actions: dict, branching_factor: int, test_c, test_o, normalizing_function) -> list[Tuple[Action, int]]:
        final_actions = OrderedDict()

        # trier les deux dictionnaires en fonction de leur cout et changer pour un ranking (0 pour le meilleur, n pour le pire)
        sorted_current_actions = sorted(current_player_actions.items(), key=lambda item: item[1])
        current_actions = OrderedDict()
        rank = -1 # pour commencer le ranking à 0
        last_score = None
        for action, score in sorted_current_actions:
            if score != last_score:
                last_score = score
                rank += 1
            current_actions[action] = rank

        sorted_opponent_actions = sorted(opponent_player_actions.items(), key=lambda item: item[1])
        opponent_actions = OrderedDict()
        rank = -1 # pour commencer le ranking à 0
        last_score = None
        for action, score in sorted_opponent_actions:
            if score != last_score:
                last_score = score
                rank += 1
            opponent_actions[action] = rank

        #  traverser les deux actions et cumuler leur ranking pour ensuite trouver les meilleures actions (ranking cumulé le plus bas)
        for action in current_actions.keys():
            # normaliser le score final
            final_score = normalizing_function(current_actions[action] + opponent_actions[action])
            final_actions[action] = final_score

        best_actions = []
        sorted_player_actions = sorted(final_actions.items(), key=lambda item: item[1], reverse=True)
        for i in range(min(branching_factor, len(sorted_player_actions))):
            best_actions.append(sorted_player_actions[i])

        # JE L'ENLEVE PAS POUR L'INSTANT CAR C'EST BON POUR LES PRINTS
        # t_final_actions = OrderedDict()
        
        # t_s_c_a = sorted(test_c.items(), key=lambda item: item[1])
        # t_c_a = OrderedDict()
        # rank = -1
        # last_score = None
        # for action, score in t_s_c_a:
        #     if score != last_score:
        #         last_score = score
        #         rank += 1
        #     t_c_a[action] = rank
        # # print("sorted current actions:", t_s_c_a)
        # # print("ranked current actions:", t_c_a)

        # t_s_o_a = sorted(test_o.items(), key=lambda item: item[1])
        # t_o_a = OrderedDict()
        # rank = -1
        # last_score = None
        # for action, score in t_s_o_a:
        #     if score != last_score:
        #         last_score = score
        #         rank += 1
        #     t_o_a[action] = rank
        # # print("sorted opponent actions:", t_s_o_a)
        # # print("ranked opponent actions:", t_o_a)

        # for action in test_c.keys():
        #     final_score = normalizing_function(t_c_a[action] + t_o_a[action])
        #     t_final_actions[action] = final_score


        # t_best_actions = []
        # test_sorted = sorted(t_final_actions.items(), key=lambda item: item[1], reverse=True)
        # for i in range(min(branching_factor, len(test_sorted))):
        #     t_best_actions.append(test_sorted[i])

        # print("best actions are:", t_best_actions)
        # if len(t_best_actions) > 1:
        #     print("current actions are: ", [(action[0], t_c_a[action[0]]) for action in t_best_actions])
        #     print("opponent actions are:", [(action[0], t_o_a[action[0]]) for action in t_best_actions])
        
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
        test_current = {}
        test_opponent = {}

        for action in current_state.get_possible_light_actions():
            try:
                heavy_action = action.get_heavy_action(self._game_info.current_state)
                current_player_score = self.calculate_cost(action, current_player_graph)
                current_player_actions[heavy_action] = current_player_score
                test_current[action.data["position"]] = current_player_score
                
                opponent_player_score = self.calculate_cost(action, opponent_player_graph)
                opponent_player_actions[heavy_action] = opponent_player_score
                test_opponent[action.data["position"]] = opponent_player_score
            except Exception as e:
                print(f"No path found for action {action.data['position']}. Action skipped.", e)

        # choisir les x meilleurs
        return self.choose_best_actions(current_player_actions, opponent_player_actions, branching_factor, test_current, test_opponent, normalizing_function)
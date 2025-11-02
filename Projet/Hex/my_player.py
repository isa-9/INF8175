import random
from player_hex import PlayerHex
from seahorse.game.action import Action
from seahorse.game.game_state import GameState
from game_state_hex import GameStateHex
from seahorse.utils.custom_exceptions import MethodNotImplementedError

from dijkstra import dijkstra

import math

class MyPlayer(PlayerHex):
    """
    Player class for Hex game

    Attributes:
        piece_type (str): piece type of the player "R" for the first player and "B" for the second player
    """

    def __init__(self, piece_type: str, name: str = "MyPlayer"):
        """
        Initialize the PlayerHex instance.

        Args:
            piece_type (str): Type of the player's game piece
            name (str, optional): Name of the player (default is "bob")
        """
        super().__init__(piece_type, name)

    def minimax_strategy(self, currentState: GameState, max_level: int) -> Action:
        heuristic = 1
        def max_value(state: GameState, current_level: int):
            if current_level >= max_level:
                # checker si possible_actions est pas vide avant de faire le choix, sinon ca chie
                possible_actions = state.get_possible_light_actions()
                action = random.choice(list(possible_actions))
                return (heuristic, action)
            
            if state.is_done():
                return state.get_player_score(self) - state.get_player_score(state.compute_next_player()), None
            score_star = - math.inf
            action_star = None

            best_branches = dijkstra(state)
            for a in best_branches:
                next_state = a.get_next_game_state()
                score, _ = min_value(next_state, current_level + 1)
                if score > score_star:
                    score_star = score
                    action_star = a
            return (score_star, action_star)

        def min_value(state: GameState, current_level: int):
            if current_level >= max_level:
                possible_actions = state.get_possible_light_actions()
                action = random.choice(list(possible_actions))
                return (heuristic, action)
            
            if state.is_done():
                return state.get_player_score(self) - state.get_player_score(state.compute_next_player()), None
            score_star = math.inf
            action_star = None

            best_branches = dijkstra(state)
            for a in best_branches:
                next_state = a.get_next_game_state()
                score, _ = max_value(next_state, current_level + 1)
                if score < score_star:
                    score_star = score
                    action_star = a
            return (score_star, action_star)
        
        return max_value(currentState, 0)[1]

    def compute_action(self, current_state: GameState, remaining_time: int = 1e9, **kwargs) -> Action:
        """
        Use the minimax algorithm to choose the best action based on the heuristic evaluation of game states.

        Args:
            current_state (GameState): The current game state.

        Returns:
            Action: The best action as determined by minimax.
        """

        #TODO: Set max_level selon remaining_time and/or current_state
        max_level = 1

        return self.minimax_strategy(current_state, max_level)

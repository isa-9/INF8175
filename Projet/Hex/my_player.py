# Soumis par
# Jeanne   Provost   (2208532)
# Isabella Santacruz (2204379)

import random
from player_hex import PlayerHex
from seahorse.game.action import Action
from seahorse.game.game_state import GameState
from game_state_hex import GameStateHex
from seahorse.utils.custom_exceptions import MethodNotImplementedError

from src_2204379_2208532.dijkstra import DijkstraCalculator

import math

def inverse_normalize(cost: int | float) -> float:
    """
    Normalize by using the inverse. Prioritizes the little distances.

    Args:
        cost (int | float): initial cost (0 at best)
    Returns:
        float: normalized score (1 at best)
    """
    return 1.0 / (1.0 + cost)


def opp_inverse_normalize(cost: int | float) -> float:
    """
    Normalize by using the inverse. Prioritizes the little distances.

    Args:
        cost (int | float): initial cost (0 at best)
    Returns:
        float: normalized score (1 at best)
    """
    return 1 - inverse_normalize(cost)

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
        self.turn = 0

    def minimax_strategy(self, currentState: GameState, max_level: int, branching_factor: int) -> Action:
        """
        Minimax strategy with alpha-beta pruning to choose the best action.

        Args:
            currentState (GameState): The current game state
            max_level (int): Maximum depth of the minimax tree
            branching_factor (int): Number of best actions to consider at each level
        Returns:
            Action: The best action as determined by minimax
        """
        dijkstra_calc = DijkstraCalculator()

        def max_value(state: GameState, current_level: int, alpha, beta):
            if state.is_done():
                return state.get_player_score(state.get_next_player()) - state.get_player_score(state.compute_next_player()), None
            
            if current_level >= max_level:
                best_action = dijkstra_calc.dijkstra(state, 1, inverse_normalize)[0]
                return (best_action[1], best_action[0])

            score_star = - math.inf
            action_star = None

            best_branches = dijkstra_calc.dijkstra(state, branching_factor, inverse_normalize)
            for a in best_branches:
                next_state = a[0].get_next_game_state()
                score, _ = min_value(next_state, current_level + 1, alpha, beta)

                if score > score_star:
                    score_star = score
                    action_star = a[0]

                alpha = max(alpha, score_star)
                if alpha >= beta:
                    break  # prune

            return (score_star, action_star)

        def min_value(state: GameState, current_level: int, alpha, beta):
            if state.is_done():
                return state.get_player_score(state.compute_next_player()) - state.get_player_score(state.get_next_player()), None
            
            if current_level >= max_level:
                best_action = dijkstra_calc.dijkstra(state, 1, opp_inverse_normalize)[0]
                return (best_action[1], best_action[0])
            
            score_star = math.inf
            action_star = None

            best_branches = dijkstra_calc.dijkstra(state, branching_factor, opp_inverse_normalize)
            for a in best_branches:
                next_state = a[0].get_next_game_state()
                score, _ = max_value(next_state, current_level + 1, alpha, beta)

                if score < score_star:
                    score_star = score
                    action_star = a[0]

                beta = min(beta, score_star)
                if beta <= alpha:
                    break  # prune

            return (score_star, action_star)
        
        return max_value(currentState, 0, -math.inf, math.inf)[1]

    def choose_hyperparameters(self, remaining_time: int = 1e9):
        """
        Choose parameters for the minimax algorithm based on the turn and remaining time.

        Args:
            remaining_time (int, optional): Remaining time for the player
        Returns:
            tuple: A tuple containing max_level and branching_factor
        """

        max_level = 3 if remaining_time > 400 and self.turn > 3 else 1
        branching_factor = 7

        return (max_level, branching_factor)


    def compute_action(self, current_state: GameState, remaining_time: int = 1e9, **kwargs) -> Action:
        """
        Use the minimax algorithm to choose the best action based on the heuristic evaluation of game states.

        Args:
            current_state (GameState): The current game state
        Returns:
            Action: The best action as determined by minimax
        """
        self.turn += 1 # TODO enlever si pas utilisé

        max_level, branching_factor = self.choose_hyperparameters(remaining_time)

        return self.minimax_strategy(current_state, max_level, branching_factor)

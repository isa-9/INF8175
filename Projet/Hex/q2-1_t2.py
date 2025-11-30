import random
from player_hex import PlayerHex
from seahorse.game.action import Action
from seahorse.game.game_state import GameState
from game_state_hex import GameStateHex
from seahorse.utils.custom_exceptions import MethodNotImplementedError

from src_old.dijkstra import DijkstraCalculator

import math

def inverse_normalize(cost: int | float) -> float:
    """Normalize by using the inverse. Prioritizes the little distances

    Args:
        cost (int | float): initial cost (0 at best)

    Returns:
        float: normalized score (1 at best)
    """
    return 1.0 / (1.0 + cost)


def opp_inverse_normalize(cost: int | float) -> float:
    """Normalize by using the inverse. Prioritizes the little distances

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

        dijkstra_calc = DijkstraCalculator()
        def max_value(state: GameState, current_level: int, alpha, beta):
            if state.is_done():
                return state.get_player_score(state.get_next_player()) - state.get_player_score(state.compute_next_player()), None
            
            if current_level >= max_level:
                # checker si possible_actions est pas vide avant de faire le choix, sinon ca chie
                best_action = dijkstra_calc.dijkstra(state, 1, inverse_normalize)[0]
                return (best_action[1], best_action[0])

            score_star = - math.inf
            action_star = None

            best_branches = dijkstra_calc.dijkstra(state, branching_factor, inverse_normalize)
            for a in best_branches:
                # if current_level == 0 and a[1] == inverse_normalize(1):
                #     # Only one tile left to win
                #     print(f"One tile left!!")
                #     return a[1], a[0]
                next_state = a[0].get_next_game_state()
                score, _ = min_value(next_state, current_level + 1, alpha, beta)
                if score > score_star:
                    score_star = score
                    action_star = a[0]
                alpha = max(alpha, score_star)
                if alpha >= beta:
                    break  # prune
            # if current_level == 0:
            #     print(f"Score chosen: {score_star}")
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

    def choose_parameters(self, remaining_time: int = 1e9):
        """
        Choose parameters for the minimax algorithm based on the turn and remaining time.

        Args:
            remaining_time (int, optional): Remaining time for the player.
        Returns:
            tuple: A tuple containing max_level and branching_factor.
        """
        max_level = 1
        branching_factor = 10

        # FIXME mettre des vraies bornes
        if self.turn <= 3:
            max_level = 1
            branching_factor = 1
        elif remaining_time <= 60:
            max_level = 1
            branching_factor = 10
        elif remaining_time <= 5:
            max_level = 1
            branching_factor = 1
        elif self.turn <= 10:
            max_level = 1
            branching_factor = 10

        # voir le nombre de coups par partie en moyenne
        # voir si mieux de prioriser un grand max_level ou un grand branching_factor : run contre greedy et check en cbm de coups on gagne en moyenne dépendamment des params et le temps que ca a pris
        # choisir x coups avec 2,10

        # mettre en commentaire quand va vouloir le tester
        # max_level = 2
        # branching_factor = 10

        # 2, 10 est moins lent
        # 3, 6 est tres lent

        return (max_level, branching_factor)


    def compute_action(self, current_state: GameState, remaining_time: int = 1e9, **kwargs) -> Action:
        """
        Use the minimax algorithm to choose the best action based on the heuristic evaluation of game states.

        Args:
            current_state (GameState): The current game state.

        Returns:
            Action: The best action as determined by minimax.
        """
        self.turn += 1

        #TODO: Set max_level selon remaining_time and/or current_state
        max_level, branching_factor = self.choose_parameters(remaining_time)

        return self.minimax_strategy(current_state, max_level, branching_factor)

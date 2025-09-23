# search.py
# ---------
# Licensing Information:  You are free to use or extend these projects for
# educational purposes provided that (1) you do not distribute or publish
# solutions, (2) you retain this notice, and (3) you provide clear
# attribution to UC Berkeley, including a link to http://ai.berkeley.edu.
# 
# Attribution Information: The Pacman AI projects were developed at UC Berkeley.
# The core projects and autograders were primarily created by John DeNero
# (denero@cs.berkeley.edu) and Dan Klein (klein@cs.berkeley.edu).
# Student side autograding was added by Brad Miller, Nick Hay, and
# Pieter Abbeel (pabbeel@cs.berkeley.edu).

# Isabella Santacruz (2204379), Jeanne Provost (2208532)


"""
In search.py, you will implement generic search algorithms which are called by
Pacman agents (in searchAgents.py).
"""

from custom_types import Direction
from pacman import GameState
from typing import Any, Tuple,List
import util

"""
In search.py, you will implement generic search algorithms which are called by
Pacman agents (in searchAgents.py).
"""

class SearchProblem:
    """
    This class outlines the structure of a search problem, but doesn't implement
    any of the methods (in object-oriented terminology: an abstract class).

    You do not need to change anything in this class, ever.
    """

    def getStartState(self)->Any:
        """
        Returns the start state for the search problem.
        """
        util.raiseNotDefined()

    def isGoalState(self, state:Any)->bool:
        """
          state: Search state

        Returns True if and only if the state is a valid goal state.
        """
        util.raiseNotDefined()

        """
    def getSuccessors(self, state:Any)->List[Tuple[Any,Direction,int]]:
          state: Search state

        For a given state, this should return a list of triples, (successor,
        action, stepCost), where 'successor' is a successor to the current
        state, 'action' is the action required to get there, and 'stepCost' is
        the incremental cost of expanding to that successor.
        """
        util.raiseNotDefined()

    def getCostOfActions(self, actions:List[Direction])->int:
        """
         actions: A list of actions to take

        This method returns the total cost of a particular sequence of actions.
        The sequence must be composed of legal moves.
        """
        util.raiseNotDefined()



def tinyMazeSearch(problem:SearchProblem)->List[Direction]:
    """
    Returns a sequence of moves that solves tinyMaze.  For any other maze, the
    sequence of moves will be incorrect, so only use this for tinyMaze.
    """
    from game import Directions
    s = Directions.SOUTH
    w = Directions.WEST
    return  [s, s, w, s, w, w, s, w]

from game import Directions

def getSolution(current_state, visited):
    solution = []
    while visited[current_state[0]][1] != Directions.STOP:
        current_state = visited[current_state[0]] # Doesn't matter if cost is not there
        solution.append(current_state[1])

    solution.reverse()
    return solution

def depthFirstSearch(problem:SearchProblem)->List[Direction]:
    """
    Search the deepest nodes in the search tree first.

    Your search algorithm needs to return a list of actions that reaches the
    goal. Make sure to implement a graph search algorithm.

    To get started, you might want to try some of these simple commands to
    understand the search problem that is being passed in:
"""
    # print("Start:", problem.getStartState())
    # print("Is the start a goal?", problem.isGoalState(problem.getStartState()))
    # print("Start's successors:", problem.getSuccessors(problem.getStartState()))

    '''
        INSÉREZ VOTRE SOLUTION À LA QUESTION 1 ICI
    '''
    start_state = problem.getStartState()

    fringe = util.Stack()
    fringe.push((start_state, Directions.STOP, 0, None))
    visited = dict() # key: position, value: Tuple[parent, Direction]
    
    while not fringe.isEmpty():
        state_info = fringe.pop()
        current_state, action, _, predecessor  = state_info
        
        if current_state in visited:
            continue

        visited[current_state] = (predecessor, action)

        if problem.isGoalState(current_state):
            return getSolution(state_info, visited)
        
        successors = problem.getSuccessors(current_state)
        for successor in successors:
            if successor[0] not in visited:
                fringe.push((*successor, current_state))

    return []


def breadthFirstSearch(problem:SearchProblem)->List[Direction]:
    """Search the shallowest nodes in the search tree first."""


    '''
        INSÉREZ VOTRE SOLUTION À LA QUESTION 2 ICI
    '''

    from game import Directions
    start_state = problem.getStartState()

    fringe = util.Queue()
    fringe.push((start_state, Directions.STOP, 0, None))
    visited = dict() # key: state, value: Tuple[parent, Direction]
    
    while not fringe.isEmpty():
        current_state = fringe.pop()

        if current_state[0] in visited:
            continue

        visited[current_state[0]] = (current_state[3], current_state[1])        

        if problem.isGoalState(current_state[0]):
            return getSolution(current_state, visited)
        
        successors = problem.getSuccessors(current_state[0])
        for successor in successors:
            if successor[0] not in visited:
                fringe.push((*successor, current_state[0]))

    return []

def uniformCostSearch(problem:SearchProblem)->List[Direction]:
    """Search the node of least total cost first."""


    '''
        INSÉREZ VOTRE SOLUTION À LA QUESTION 3 ICI
    '''

    start_state = problem.getStartState()

    fringe = util.PriorityQueue()
    fringe.push((start_state, Directions.STOP, 0, None), 0)
    visited = dict() # key: position, value: Tuple[parent, Direction]
    
    while not fringe.isEmpty():
        current_state = fringe.pop()

        if current_state[0] in visited:
            continue

        visited[current_state[0]] = (current_state[3], current_state[1])

        if problem.isGoalState(current_state[0]):
            break
        
        successors = problem.getSuccessors(current_state[0])
        for successor in successors:
            if successor[0] not in visited:
                fringe.push(
                    (successor[0], successor[1], current_state[2] + successor[2], current_state[0]),
                    current_state[2] + successor[2]
                )
        
    # Find solution
    solution = []
    while visited[current_state[0]][1] != Directions.STOP:
        current_state = visited[current_state[0]] # Doesn't matter if cost is not there
        solution.append(current_state[1])

    solution.reverse()
    return solution

def nullHeuristic(state:GameState, problem:SearchProblem=None)->List[Direction]:
    """
    A heuristic function estimates the cost from the current state to the nearest
    goal in the provided SearchProblem.  This heuristic is trivial.
    """
    return 0

def aStarSearch(problem:SearchProblem, heuristic=nullHeuristic)->List[Direction]:
    """Search the node that has the lowest combined cost and heuristic first."""
    '''
        INSÉREZ VOTRE SOLUTION À LA QUESTION 4 ICI
    '''
    
    start_state = problem.getStartState()

    fringe = util.PriorityQueue()
    fringe.push((start_state, Directions.STOP, 0, None), 0)
    visited = dict() # key: position, value: Tuple[parent, Direction]
    
    while not fringe.isEmpty():
        current_state = fringe.pop()

        if current_state[0] in visited:
            continue

        visited[current_state[0]] = (current_state[3], current_state[1])

        if problem.isGoalState(current_state[0]):
            break
        
        successors = problem.getSuccessors(current_state[0])
        for successor in successors:
            if successor[0] not in visited:
                fringe.push(
                    (successor[0], successor[1], current_state[2] + successor[2], current_state[0]),
                    current_state[2] + successor[2] + heuristic(successor[0], problem)
                )
        
    # Find solution
    solution = []
    while visited[current_state[0]][1] != Directions.STOP:
        current_state = visited[current_state[0]] # Doesn't matter if cost is not there
        solution.append(current_state[1])

    solution.reverse()
    return solution


# Abbreviations
bfs = breadthFirstSearch
dfs = depthFirstSearch
astar = aStarSearch
ucs = uniformCostSearch

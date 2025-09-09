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

def depthFirstSearch(problem:SearchProblem)->List[Direction]:
    """
    Search the deepest nodes in the search tree first.

    Your search algorithm needs to return a list of actions that reaches the
    goal. Make sure to implement a graph search algorithm.

    To get started, you might want to try some of these simple commands to
    understand the search problem that is being passed in:
"""
    print("Start:", problem.getStartState())
    print("Is the start a goal?", problem.isGoalState(problem.getStartState()))
    print("Start's successors:", problem.getSuccessors(problem.getStartState()))

    '''
        INSÉREZ VOTRE SOLUTION À LA QUESTION 1 ICI
    '''
    from game import Directions
    start_state = problem.getStartState()

    fringe = util.Stack()
    fringe.push((start_state, Directions.STOP, 0, None))
    visited = { start_state: (None, Directions.STOP) } # key: position, value: Tuple[parent, Direction]
    
    while not fringe.isEmpty():
        current_state = fringe.pop()
        # print('current_state: ', current_state)
        visited[current_state[0]] = (current_state[3], current_state[1])

        if problem.isGoalState(current_state[0]):
            break
        
        successors = problem.getSuccessors(current_state[0])
        for successor in successors:
            if successor[0] not in visited:
                fringe.push((*successor, current_state[0]))
        
    # Find solution
    # print('\n\nVisited dict:', visited)
    # print('\n')
    solution = []
    while visited[current_state[0]][1] != Directions.STOP:
        # print(f'current pos: {current_state[0]}, direction to get here: {current_state[1]}')
        current_state = visited[current_state[0]] # Doesn't matter if cost is not there
        solution.append(current_state[1])

    solution.reverse()
    return solution


def breadthFirstSearch(problem:SearchProblem)->List[Direction]:
    """Search the shallowest nodes in the search tree first."""


    '''
        INSÉREZ VOTRE SOLUTION À LA QUESTION 2 ICI
    '''

    from game import Directions
    start_state = problem.getStartState()

    fringe = util.Queue()
    fringe.push((start_state, Directions.STOP, 0, None))
    visited = { start_state: (None, Directions.STOP) } # key: position, value: Tuple[parent, Direction]
    
    while not fringe.isEmpty():
        current_state = fringe.pop()
        visited[current_state[0]] = (current_state[3], current_state[1])

        if problem.isGoalState(current_state[0]):
            break
        
        successors = problem.getSuccessors(current_state[0])
        for successor in successors:
            if successor[0] not in visited:
                fringe.push((*successor, current_state[0]))
        
    # Find solution
    solution = []
    while visited[current_state[0]][1] != Directions.STOP:
        current_state = visited[current_state[0]] # Doesn't matter if cost is not there
        solution.append(current_state[1])

    solution.reverse()
    return solution

def uniformCostSearch(problem:SearchProblem)->List[Direction]:
    """Search the node of least total cost first."""


    '''
        INSÉREZ VOTRE SOLUTION À LA QUESTION 3 ICI
    '''

    from game import Directions
    start_state = problem.getStartState()

    fringe = util.PriorityQueue()
    fringe.push((start_state, Directions.STOP, 0, None), 0)
    visited = { start_state: (None, Directions.STOP) } # key: position, value: Tuple[parent, Direction]
    
    while not fringe.isEmpty():
        current_state = fringe.pop()
        visited[current_state[0]] = (current_state[3], current_state[1])

        if problem.isGoalState(current_state[0]):
            break
        
        successors = problem.getSuccessors(current_state[0])
        for successor in successors:
            if successor[0] not in visited:
                fringe.push((*successor, current_state[0]), current_state[2])
        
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

def getPath(successors, state):
    path = []
    while successors[state][0] is not None:
        path.append(successors[state][1])
        state = successors[state][0]
    path.reverse()
    return path

def aStarSearch(problem:SearchProblem, heuristic=nullHeuristic)->List[Direction]:
    """Search the node that has the lowest combined cost and heuristic first."""
    '''
        INSÉREZ VOTRE SOLUTION À LA QUESTION 4 ICI
    '''
    current_state = problem.getStartState()
    visited = set()
    fringe = util.PriorityQueue()
    fringe.push(current_state, 0 + heuristic(current_state, problem))
    successors = {current_state: (None, None)} # position : (parent, action)

    while not fringe.isEmpty():
        current_state = fringe.pop()
        visited.add(current_state)
        if problem.isGoalState(current_state):
            return getPath(successors, current_state)
        else:
            for (successor, action, cost) in problem.getSuccessors(current_state):
                if successor not in visited:
                    successors[successor] = (current_state, action)
                    fringe.push(successor, cost + heuristic(successor, problem))

    return []


# Abbreviations
bfs = breadthFirstSearch
dfs = depthFirstSearch
astar = aStarSearch
ucs = uniformCostSearch

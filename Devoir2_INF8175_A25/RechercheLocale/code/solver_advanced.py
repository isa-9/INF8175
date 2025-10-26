import random
import time

from schedule import Schedule

def generate_initial_solution(schedule: Schedule) -> dict:

    random_course_list = list(schedule.course_list)[:]
    # TODO : enlever le seed
    random.seed(10)
    random.shuffle(random_course_list)

    inverted_s: dict[int, set] = {}
    for course in random_course_list:
        slot = 1
        conflicts = schedule.get_node_conflicts(course)
        while slot in inverted_s and len(inverted_s[slot].intersection(conflicts)) > 0:
            slot += 1

        if slot not in inverted_s:
            inverted_s[slot] = set()

        inverted_s[slot].add(course)
    
    s = {}
    for key, value_set in inverted_s.items():
        for value in value_set:
            s[value] = key
    return s

def solve(schedule):
    """
    Your solution of the problem
    :param schedule: object describing the input
    :return: a list of tuples of the form (c,t) where c is a course and t a time slot. 
    """
    # Add here your agent
    start_time = time.time()

    SAFE_STOP = 10
    MAX_TIME = 5 * 60 - SAFE_STOP

    s = generate_initial_solution(schedule)
    best_s = s

    # while time.time() - start_time < MAX_TIME:

    return s
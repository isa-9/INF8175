# Soumis par
# Jeanne   Provost   (2208532)
# Isabella Santacruz (2204379)

import math
import random
import time

from schedule import Schedule

def generate_initial_solution(schedule: Schedule) -> dict:

    random_course_list = list(schedule.course_list)[:]
    random.shuffle(random_course_list)

    s: dict[int, set] = {}
    for course in random_course_list:
        slot = 1
        conflicts = schedule.get_node_conflicts(course)
        while slot in s and len(s[slot].intersection(conflicts)) > 0:
            slot += 1

        if slot not in s:
            s[slot] = set()

        s[slot].add(course)

    return s

def new_solution(schedule: Schedule, s: dict[int, set]):
    s_copy = s.copy()
    random_slot = random.randint(1, math.floor(len(s_copy)/2))
    removed_course = s_copy[random_slot]
    del s_copy[random_slot]

    new_s = {}
    for i, key in enumerate(sorted(s_copy.keys()), start=1):
        new_s[i] = s_copy[key]

    for course in removed_course:
        slot = 1
        conflicts = schedule.get_node_conflicts(course)
        while slot in new_s and len(new_s[slot].intersection(conflicts)) > 0:
            slot += 1

        if slot not in new_s:
            new_s[slot] = set()

        new_s[slot].add(course)
    
    return new_s


def local_search(schedule: Schedule, remaining_time: int):
    start_time = time.time()
    s = generate_initial_solution(schedule)
    best_s = s

    MAX_SAME_SCORE = 5
    n_same_score = 0

    while n_same_score < MAX_SAME_SCORE and time.time() - start_time < remaining_time:
        s = new_solution(schedule, s)
        if len(s.keys()) < len(best_s.keys()):
            best_s = s
            n_same_score = 0
        else:
            n_same_score += 1

    return best_s

def solve(schedule):
    """
    Your solution of the problem
    :param schedule: object describing the input
    :return: a list of tuples of the form (c,t) where c is a course and t a time slot. 
    """
    start_time = time.time()

    MAX_TIME = 3*60

    s = generate_initial_solution(schedule)
    best_s = s

    while time.time() - start_time < MAX_TIME:
        s = local_search(schedule, time.time() - start_time < MAX_TIME)
        if len(s.keys()) < len(best_s.keys()):
            print(len(s.keys()))
            best_s = s

    final_solution = {}
    for key, value_set in best_s.items():
        for value in value_set:
            final_solution[value] = key

    return final_solution
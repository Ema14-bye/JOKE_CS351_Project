import csv
import ast
import time
import random


def read_csv(name: str):
    """Reads the CSV file into a list of row dictionaries."""
    with open(name, mode="r", encoding="utf-8") as file:
        csv_reader = csv.DictReader(file)
        return list(csv_reader)


def safe_parse_list(val: str) -> list:
    """Evaluates list-like strings and flattens one level of accidental nesting."""
    if not val or not val.strip():
        return []

    parsed = ast.literal_eval(val.strip())
    if isinstance(parsed, list):
        flat_list = []
        for item in parsed:
            if isinstance(item, list):
                flat_list.extend([str(sub_item).strip() for sub_item in item])
            else:
                flat_list.append(str(item).strip())
        return flat_list
    return [str(parsed).strip()]


def parse_prereq_groups(val: str) -> list[list[str]]:
    """
    Parses prerequisites into list[list[str]]
    - Each inner bracket is an OR group (any course inside satisfies it).
    - Separate brackets/items are AND requirements (every group must be satisfied).
    """
    if not val or not val.strip():
        return []

    parsed = ast.literal_eval(val.strip())
    if not isinstance(parsed, list):
        cleaned = str(parsed).strip()
        return [[cleaned]] if cleaned else []

    if all(not isinstance(item, list) for item in parsed):
        cleaned_items = [str(item).strip() for item in parsed if str(item).strip()]
        return [cleaned_items] if cleaned_items else []

    groups: list[list[str]] = []
    for item in parsed:
        if isinstance(item, list):
            or_group = [str(sub).strip() for sub in item if str(sub).strip()]
            if or_group:
                groups.append(or_group)
        elif str(item).strip():
            groups.append([str(item).strip()])
    return groups


def prereqs_satisfied(prereq_groups: list[list[str]], completed: set[str]) -> bool:
    """Returns True if every AND group has at least one OR option completed."""
    if not prereq_groups:
        return True
    return all(
        any(course_id in completed for course_id in or_group)
        for or_group in prereq_groups
    )


def parse_priority(val) -> int:
    """Parses course priority (1 = core, 2 = elective), defaulting to 2."""
    if val is None or not str(val).strip():
        return 2
    return int(str(val).strip())


def load_catalog(datalist: list) -> dict:
    """Creates the course catalog dictionary from CSV rows."""
    catalog = {}

    # Initialize the nodes
    for row in datalist:
        cid = row["id"].strip()
        prereq_groups = parse_prereq_groups(row["prerequisites"])
        catalog[cid] = {
            "id": cid,
            "credits": int(row["credits"].strip()),
            "prerequisites": prereq_groups,
            "corequisites": safe_parse_list(row["corequisites"]),
            "terms": safe_parse_list(row["terms"]),
            "offered": row["offered"].strip(),
            "meeting_times": safe_parse_list(row["meeting_times"]),
            "course_requirements": safe_parse_list(row["course_requirements"]),
            "priority": parse_priority(row.get("priority")),
            "dependents": [], 
        }

    # Build outgoing prerequisite edges across all OR-groups
    for cid, data in catalog.items():
        seen_prereqs = set()
        for or_group in data["prerequisites"]:
            for prereq in or_group:
                if prereq in catalog and prereq not in seen_prereqs:
                    catalog[prereq]["dependents"].append(cid)
                    seen_prereqs.add(prereq)

    return catalog


def parse_time_slot(time_str):
    """Parses a time string like 'MWF 12:00-13:00' into days and start/end minutes."""
    if not time_str or not time_str.strip():
        return None, 0, 0

    parts = time_str.strip().split()
    days = set(parts[0])  # e.g. {'M', 'W', 'F'}
    start_str, end_str = parts[1].split("-")

    def to_minutes(t_str):
        h, m = map(int, t_str.split(":"))
        return h * 60 + m

    return days, to_minutes(start_str), to_minutes(end_str)


def single_slot_conflicts(slot_a, slot_b) -> bool:
    """Checks if two individual time slot strings overlap on any day/time."""
    if not slot_a or not slot_b:
        return False
    days_a, start_a, end_a = parse_time_slot(slot_a)
    days_b, start_b, end_b = parse_time_slot(slot_b)
    if not days_a or not days_b:
        return False
    if days_a.intersection(days_b):
        return max(start_a, start_b) < min(end_a, end_b)
    return False


def choose_slot_for_course(meeting_times, occupied_slots):
    """
    Treats meeting_times as OR-options: returns the first slot that does not
    conflict with occupied_slots, or None if no time slot is needed. Returns
    False if meeting_times has options and every option conflicts.
    """
    valid_options = [t for t in meeting_times if t and t.strip()]
    if not valid_options:
        return None

    for option in valid_options:
        if not any(single_slot_conflicts(option, occ) for occ in occupied_slots):
            return option
    return False


def assign_bundle_slots(bundle, catalog, occupied_slots):
    """
    Finds one non-conflicting time slot per course in bundle (treating each
    course's meeting_times as OR-options). Returns dict {cid: chosen_slot} or None.
    """
    assignments = {}
    temp_occupied = list(occupied_slots)

    for cid in bundle:
        chosen = choose_slot_for_course(catalog[cid]["meeting_times"], temp_occupied)
        if chosen is False:
            return None
        assignments[cid] = chosen
        if chosen:
            temp_occupied.append(chosen)

    return assignments


def get_coreq_bundle(course_id, catalog, completed, already_in_sem, current_term):
    """
    Returns [course_id, ...needed_coreqs] if all uncompleted corequisites can be
    taken together in current_term; otherwise returns None.
    """
    bundle = []
    visited = set()
    queue = [course_id]

    while queue:
        curr_id = queue.pop(0)
        if curr_id in visited:
            continue
        visited.add(curr_id)

        if curr_id not in catalog:
            return None
        if curr_id in completed:
            continue

        curr_data = catalog[curr_id]
        if current_term not in curr_data["terms"]:
            return None
        if not prereqs_satisfied(curr_data["prerequisites"], completed):
            return None

        if curr_id not in already_in_sem:
            bundle.append(curr_id)

        for coreq_id in curr_data["corequisites"]:
            if coreq_id not in completed and coreq_id not in visited:
                queue.append(coreq_id)

    return bundle


def rand_greedy_schedule(catalog, max_semesters=30, max_credits_per_sem=16, consec_no_improvement = 15, rand_priority_max = 5):
    """Schedules courses greedily by priority (randomly assigned) while enforcing corequisites, requiring
       a certain number of consecutive runs (consec_no_improvement) without semester improvement before it stops.
       Fewer incomplete courses with the same semesters are not counted as an improvement but do update the best
       semester plan and completion variables."""
    best_semplan=[]
    num_con = 0
    best_time = 9999999999999 #there's no integer infinity lmao
    best_comp = set()
    while num_con < consec_no_improvement:
        completed = set()
        semester_plans = []
        incomplete = set(catalog.keys())

        def get_term_name(sem_num):
            return "Fall" if sem_num % 2 != 0 else "Spring"

        for sem in range(1, max_semesters + 1):
            current_term = get_term_name(sem)
            semester_credits = 0
            semester_courses = []
            chosen_slots = {}
            occupied_slots = []
            scheduled_set = set()

            # Find all candidate courses available in this term whose prereqs are met
            candidates = []
            for cid, data in catalog.items():
                if cid in completed:
                    continue
                if current_term not in data["terms"]:
                    continue
                if not prereqs_satisfied(data["prerequisites"], completed):
                    continue
                data["priority"] = random.randint(1, rand_priority_max)# yay the silly line
                candidates.append(data)

            # Priority 1 comes before priority 2, which comes before priority 3...
            candidates.sort(
                key=lambda x: (x["priority"])
            )

            for course in candidates:
                cid = course["id"]
                if cid in scheduled_set:
                    continue

                bundle = get_coreq_bundle(
                    cid, catalog, completed, scheduled_set, current_term
                )
                if not bundle:
                    continue

                bundle_credits = sum(catalog[b_id]["credits"] for b_id in bundle)
                if semester_credits + bundle_credits > max_credits_per_sem:
                    continue

                slot_assignments = assign_bundle_slots(bundle, catalog, occupied_slots)
                if slot_assignments is None:
                    continue

                for b_id in bundle:
                    semester_courses.append(b_id)
                    scheduled_set.add(b_id)
                    slot = slot_assignments[b_id]
                    chosen_slots[b_id] = slot
                    if slot:
                        occupied_slots.append(slot)
                semester_credits += bundle_credits

            for cid in semester_courses:
                completed.add(cid)
                incomplete.discard(cid)#this feels kind of redundant but I figured that it was better than creating a set of the full course list when I want to use it

            semester_plans.append({
                "semester": sem,
                "term": current_term,
                "courses": semester_courses,
                "slots": chosen_slots,
                "total_credits": semester_credits,
            })
            if len(incomplete) == 0:
                break
        if sem < best_time:
            best_time = sem
            num_con = 0
            best_semplan = semester_plans
            best_comp = completed
        if sem == best_time: #idk if this should reset the consecutive counter but i figured this was probably fine
            if len(best_comp) < len(completed):
                best_semplan = semester_plans
                best_comp = completed
        if sem >= best_time:
            num_con+=1

    return best_semplan, best_comp



if __name__ == "__main__":
    start = time.perf_counter()
    catalog = load_catalog(read_csv("courses_200.csv"))
    plan, completed = rand_greedy_schedule(catalog, 120, 18, 40)

    for sem_info in plan:
        print(
            f"--- Semester {sem_info['semester']} ({sem_info['term']}) "
            f"| Credits: {sem_info['total_credits']} ---"
        )
        for cid in sem_info["courses"]:
            c = catalog[cid]
            picked_slot = sem_info["slots"].get(cid)
            print(
                f"  [{cid}] (P{c['priority']}) Slot: {picked_slot} "
                f"(Options: {c['meeting_times']}, Prereqs: {c['prerequisites']}, "
                f"Coreqs: {c['corequisites']})"
            )
        print()

    all_courses = set(catalog.keys())
    unmet = all_courses - completed
    if unmet:
        print(f"{len(unmet)} Leftover: {sorted(unmet)}")
    end = time.perf_counter()
    print("Execution time:", end - start, "seconds")
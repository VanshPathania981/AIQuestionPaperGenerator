
import random

from app.ml.predict import predict_difficulty


def remove_duplicate_questions(questions):
    unique_questions = []
    seen_questions = set()

    for question in questions:
        normalized_text = " ".join(
            question.question_text.lower().split()
        )

        if normalized_text not in seen_questions:
            seen_questions.add(normalized_text)
            unique_questions.append(question)

    return unique_questions

def normalize_difficulty(value):
    if not value:
        return None

    value = str(value).strip().lower()

    if value in ["easy", "medium", "hard"]:
        return value.capitalize()

    return None

def get_question_difficulty(question):

    # 1. Validate required question information
    if not question.question_text or not question.question_type:
        return normalize_difficulty(question.difficulty)

    if question.marks is None or not question.topic:
        return normalize_difficulty(question.difficulty)

    # 2. Prefer AI-predicted difficulty
    try:
        result = predict_difficulty(
            question_text=question.question_text,
            question_type=question.question_type,
            marks=question.marks,
            topic_name=question.topic.name,
            subject_name=question.topic.syllabus.subject.name
        )

        predicted = result.get("predicted_difficulty")
        normalized = normalize_difficulty(predicted)

        if normalized:
            return normalized

    except Exception as error:
        print("ML difficulty prediction failed:", error)

    # 3. Fall back to faculty/database difficulty
    return normalize_difficulty(question.difficulty)

def generate_question_paper(
    questions,
    total_marks,
    easy_percentage=30,
    medium_percentage=40,
    hard_percentage=30,
):
    # 1. Validate input
    if easy_percentage + medium_percentage + hard_percentage != 100:
        raise ValueError("Difficulty percentages must total 100")

    if total_marks <= 0:
        raise ValueError("Total marks must be greater than zero")

    if any(p < 0 for p in [
        easy_percentage,
        medium_percentage,
        hard_percentage
    ]):
        raise ValueError("Difficulty percentages cannot be negative")

    # 2. Remove duplicate questions
    questions = remove_duplicate_questions(list(questions))

    random.shuffle(questions)

    # 3. Classify questions using database labels or ML
    candidates = {
        "Easy": [],
        "Medium": [],
        "Hard": []
    }

    for question in questions:

        if question.marks is None or question.marks <= 0:
            continue

        difficulty = get_question_difficulty(question)

        if difficulty in candidates:
            candidates[difficulty].append(question)

    # 4. Calculate target marks
    targets = {
        "Easy": total_marks * easy_percentage / 100,
        "Medium": total_marks * medium_percentage / 100,
        "Hard": total_marks * hard_percentage / 100,
    }

    selected = []
    used_ids = set()

    difficulty_totals = {
        "Easy": 0,
        "Medium": 0,
        "Hard": 0
    }

    remaining_marks = total_marks

    # 5. First select questions according to difficulty targets
    for difficulty in ["Easy", "Medium", "Hard"]:

        difficulty_questions = sorted(
            candidates[difficulty],
            key=lambda q: q.marks
        )

        for question in difficulty_questions:

            if question.id in used_ids:
                continue

            marks = question.marks

            if marks > remaining_marks:
                continue

            if difficulty_totals[difficulty] + marks <= targets[difficulty]:

                selected.append(question)
                used_ids.add(question.id)

                difficulty_totals[difficulty] += marks
                remaining_marks -= marks

    # 6. Fill remaining marks using available questions
    remaining_questions = []

    for difficulty in ["Easy", "Medium", "Hard"]:

        for question in candidates[difficulty]:

            if question.id not in used_ids:
                remaining_questions.append(
                    (question, difficulty)
                )

    # Prefer categories furthest below their target
    remaining_questions.sort(
        key=lambda item: (
            targets[item[1]] - difficulty_totals[item[1]]
        ),
        reverse=True
    )

    for question, difficulty in remaining_questions:

        if remaining_marks == 0:
            break

        if question.id in used_ids:
            continue

        if question.marks <= remaining_marks:

            selected.append(question)
            used_ids.add(question.id)

            difficulty_totals[difficulty] += question.marks
            remaining_marks -= question.marks

    # 7. Return generation results
    return {
        "questions": selected,
        "total_marks": total_marks - remaining_marks,
        "requested_marks": total_marks,
        "remaining_marks": remaining_marks,
        "difficulty_distribution": difficulty_totals
    }

def select_section_questions(
    questions,
    question_type,
    required_marks,
    easy_percentage=30,
    medium_percentage=40,
    hard_percentage=30
):
    if easy_percentage + medium_percentage + hard_percentage != 100:
        raise ValueError("Difficulty percentages must total 100")

    if required_marks <= 0:
        raise ValueError("Required marks must be greater than zero")

    candidates = []
    difficulty_by_question = {}

    for question in questions:

        if str(question.question_type).strip().upper() != str(question_type).strip().upper():
            continue

        if question.marks is None or question.marks <= 0:
            continue

        if not float(question.marks).is_integer():
            continue

        difficulty = get_question_difficulty(question)

        if difficulty not in ["Easy", "Medium", "Hard"]:
            continue

        candidates.append(question)
        difficulty_by_question[id(question)] = difficulty

    random.shuffle(candidates)

    targets = {
        "Easy": required_marks * easy_percentage / 100,
        "Medium": required_marks * medium_percentage / 100,
        "Hard": required_marks * hard_percentage / 100
    }

    # Dynamic programming to find an exact marks combination
    dp = {(0, 0, 0, 0): []}

    for index, question in enumerate(candidates):

        marks = int(question.marks)
        difficulty = difficulty_by_question[id(question)]

        for state, selected in list(dp.items()):

            total, easy, medium, hard = state

            new_total = total + marks

            if new_total > required_marks:
                continue

            new_easy = easy
            new_medium = medium
            new_hard = hard

            if difficulty == "Easy":
                new_easy += marks
            elif difficulty == "Medium":
                new_medium += marks
            else:
                new_hard += marks

            new_state = (
                new_total,
                new_easy,
                new_medium,
                new_hard
            )

            if new_state not in dp:
                dp[new_state] = selected + [index]

    best_state = None
    best_score = float("inf")

    for state in dp:

        total, easy, medium, hard = state

        if total != required_marks:
            continue

        score = (
            abs(easy - targets["Easy"])
            + abs(medium - targets["Medium"])
            + abs(hard - targets["Hard"])
        )

        if score < best_score:
            best_score = score
            best_state = state

    if best_state is None:
        return None

    return [
        candidates[i]
        for i in dp[best_state]
    ]

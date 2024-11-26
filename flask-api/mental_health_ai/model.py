import json

def load_questions():
    with open("questions.json", "r") as file:
        return json.load(file)

def load_responses():
    with open("responses.json", "r") as file:
        return json.load(file)

def analyze_mood(answers):
    """
    Analyze the mood based on user answers.
    - answers: List of values selected by the user.
    Returns a mood level.
    """
    score = sum(answers)
    if score <= len(answers) * 1.5:
        return "low"
    elif score <= len(answers) * 2.5:
        return "medium"
    else:
        return "high"

def get_response(mood):
    responses = load_responses()
    return responses.get(mood, {})

from flask import Flask, jsonify, request
import traceback
import base64
import cv2
import numpy as np
from deepface import DeepFace
import json
import random

app = Flask(__name__)

# Load questions from JSON file
with open('questions.json', 'r') as f:
    questions = json.load(f)

# Load responses from JSON file
with open('responses.json', 'r') as f:
    mood_responses = json.load(f)

# Load mood responses with multiple options from JSON file
with open('mood_responses.json', 'r') as f:
    mood_responsess = json.load(f)

# Global variable to track used question IDs
used_questions = set()

@app.route('/questions', methods=['GET'])
def get_questions():
    global used_questions
    if len(used_questions) >= len(questions):
        # Reset if all questions have been used
        used_questions = set()
    
    # Randomly select 10 questions
    selected_questions = random.sample(
        [q for q in questions if q['id'] not in used_questions],
        10
    )
    
    # Update used questions
    used_questions.update(q['id'] for q in selected_questions)
    
    return jsonify(selected_questions)

@app.route('/analyze', methods=['POST'])
def analyze_responses():
    data = request.json
    if 'responses' not in data:
        return jsonify({'error': 'No responses provided'}), 400

    responses = data['responses']

    # Simple analysis based on the responses
    score = sum(response['value'] for response in responses)

    # Determine mood response based on the score
    mood_message = {}
    if score <= 10:
        mood = random.choice(["low", "very_low"])
    elif 11 <= score <= 20:
        mood = "medium"
    else:
        mood = random.choice(["high", "very_high"])

    # Randomly select response and recommendation for the mood
    response_text = random.choice(mood_responses[mood]["responses"])
    recommendation_text = random.choice(mood_responses[mood]["recommendations"])

    return jsonify({
        'score': score,
        'response': response_text,
        'recommendation': recommendation_text
    })

@app.route('/face-recognition', methods=['POST'])
def analyze_face():
    try:
        data = request.json
        if 'image' not in data:
            return jsonify({'error': 'No image data provided'}), 400

        # Decode the base64 image data
        image_data = data['image']
        if ',' in image_data:
            image_data = image_data.split(",")[1]
        image_bytes = base64.b64decode(image_data)
        np_arr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        # Analyze the face for emotions using DeepFace
        analysis = DeepFace.analyze(image, actions=['emotion'])

        # Get the dominant emotion
        emotion = analysis[0]['dominant_emotion']
        print(f"Detected emotion: {emotion}")

        # Get the mood response based on the detected emotion
        mood_message = mood_responsess.get(emotion, {
            "responses": ["Emotion not recognized."],
            "recommendations": ["Consider exploring more about your feelings."]
        })

        # Select a random response and recommendation
        response = random.choice(mood_message["responses"])
        recommendation = random.choice(mood_message["recommendations"])

        return jsonify({
            "emotion": emotion,
            "response": response,
            "recommendation": recommendation
        }), 200

    except Exception as e:
        print(f"Error processing face data: {e}")
        traceback.print_exc()
        return jsonify({'error': 'Failed to process face data', 'details': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)

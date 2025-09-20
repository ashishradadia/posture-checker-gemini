from flask import Flask, request, jsonify
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='.', static_url_path='')

@app.route('/')
def index():
    return app.send_static_file('index.html')

# Configure the Gemini API key
genai.configure(api_key=os.environ["GOOGLE_API_KEY"])

# Create the Gemini model
model = genai.GenerativeModel('gemini-2.0-flash')

@app.route('/api/check_posture', methods=['POST'])
def check_posture():
    data = request.get_json()
    landmarks = data.get('landmarks')

    if not landmarks:
        return jsonify({'error': 'No landmarks provided'}), 400

    # Create a prompt for the Gemini API
    prompt = (
        "Here are the 3D landmarks of a person's pose, detected by MediaPipe Holistic. "
        "Please analyze this posture. Is it correct? What suggestions do you have to improve it? "
        "Provide a short, clear feedback in 2-3 sentences. "
        "For example: 'Your posture is a bit slouched. Try to sit up straight and pull your shoulders back.'"
        "\n\nLandmarks data:\n"
        f"{landmarks}"
    )

    try:
        response = model.generate_content(prompt)
        feedback = response.text
    except Exception as e:
        print(f"Error generating content from Gemini: {e}")
        feedback = "Could not get feedback from the AI at the moment."

    return jsonify({'feedback': feedback})

if __name__ == '__main__':
    app.run(debug=True)

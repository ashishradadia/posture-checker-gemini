import google.generativeai as genai
import os

class PostureImprovementAgent:
    def __init__(self):
        # Configure the Gemini API key
        genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
        # Create the Gemini model
        self.model = genai.GenerativeModel('gemini-pro')

    def get_posture_feedback(self, landmarks):
        if not landmarks:
            return "No landmarks provided"

        # Create a prompt for the Gemini API
        prompt = (
            "You are a posture improvement agent. Your goal is to analyze the following 3D landmarks of a person's pose, detected by MediaPipe Holistic, and provide suggestions for improvement. "
            "Is the posture correct? What suggestions do you have to improve it? "
            "Provide a short, clear, and encouraging feedback in 2-3 sentences. "
            "For example: 'Your posture is a bit slouched. Try to sit up straight and pull your shoulders back. You can do it!'"
            "\n\nLandmarks data:\n"
            f"{landmarks}"
        )

        try:
            response = self.model.generate_content(prompt)
            feedback = response.text
        except Exception as e:
            print(f"Error generating content from Gemini: {e}")
            feedback = "Could not get feedback from the AI at the moment."

        return feedback
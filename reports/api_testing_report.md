# API Testing Report

**Codomax Generative AI Internship – Module 03**

**Project:** AI Chat Assistant  
**Technologies:** Python, Streamlit, Google Gemini API, Groq API

## 1. Objective

The objective of this testing is to verify API connectivity, AI response generation, Streamlit integration, error handling, and conversation history in the AI Chat Assistant.

## 2. Groq API Testing

**Model:** `openai/gpt-oss-20b`

Test performed:
- API key configuration: Pass
- Groq SDK installation: Pass
- API connection: Pass
- AI response generation: Pass
- Python integration: Pass

**Status: Passed**

**Observation:** The Groq API successfully generated responses to user questions using the Python application.

## 3. Gemini API Testing

**Model:** `gemini-3.8-flash`

Test performed:
- API key configuration: Previously configured
- API connection: Previously working
- Current API request: Failed due to quota exhaustion

**Error:** `429 RESOURCE_EXHAUSTED`

**Status: Blocked by free-tier quota**

**Observation:** The Gemini API returned a daily free-tier request limit error. The integration remains configured, but further testing must wait until quota becomes available.

## 4. Streamlit Integration Testing

Evaluation:
- Streamlit application launched: Pass
- Chat interface displayed: Pass
- Groq provider integration: Pass
- AI responses displayed: Pass
- User messages displayed: Pass
- Assistant messages displayed: Pass

**Status: Passed**

**Observation:** The Streamlit application successfully connected to Groq and displayed generated responses.

## 5. Conversation History Testing

Test cases:

| Test Input | Expected Result | Status |
|---|---|---|
| My name is Dhruv. | Chatbot responds to the introduction | Pass |
| I am a BCA student. | Chatbot responds to the information | Pass |
| What is my name? | Dhruv | Pass |
| Which course am I studying? | BCA | Pass |

**Status: Passed**

**Observation:** The chatbot correctly recalled the user's name and educational course from previous messages in the same conversation.

## 6. Error Handling

Observed errors:
- Gemini HTTP 429: Daily quota exhausted.
- Gemini HTTP 503: Temporary service unavailability encountered during earlier testing.
- Groq HTTP 404: Initial model identifier was unavailable.

Improvements:
- Updated the Groq model identifier to `openai/gpt-oss-20b`.
- Added API error handling.
- Added user-friendly quota and service-unavailable messages.

**Groq model correction: Successfully tested.**

## 7. Overall Testing Summary

| Component | Result |
|---|---|
| Groq API | Pass |
| Gemini API | Quota issue |
| Streamlit integration | Pass |
| AI response generation | Pass |
| Conversation history | Pass |
| Error handling | Partially tested |

## 8. Conclusion

The AI Chat Assistant successfully integrates the Groq API with a Streamlit-based chat interface.

The application generates AI responses and maintains conversation history during the current chat session.

Gemini integration is configured, but additional testing is pending because the free-tier daily request quota was exhausted.

Overall, the project demonstrates practical experience with Python API integration, Generative AI, Streamlit, environment variables, and conversational AI applications.

## 9. Future Improvements

1. Restore and verify Gemini API access after quota availability.
2. Implement automatic fallback between Groq and Gemini.
3. Improve conversation history management.
4. Add better exception handling and logging.
5. Deploy the chatbot for public access.

import sys
import fastapi
import groq
import pytest

print("CareerAI Environment Check")
print("--------------------------")
print("Python version:", sys.version)
print("FastAPI version:", fastapi.__version__)
print("Groq package:", groq.__version__)
print("Pytest version:", pytest.__version__)
print("Setup check completed successfully!")
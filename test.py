import sys
import os

with open("result.txt", "w") as f:
    f.write("Python version: " + sys.version + "\n")
    f.write("Working directory: " + os.getcwd() + "\n")
    try:
        import flask, sklearn, pandas, numpy, joblib
        f.write("All imports successful!\n")
    except Exception as e:
        f.write("Import failed: " + str(e) + "\n")

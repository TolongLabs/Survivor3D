"""
Main entry point for the game.
"""

from game import Game

if __name__ == "__main__":
    game = Game()
    game.run()

""" How to run the game?

---------- Macos ----------
1. Open Terminal  
2. python3 -m venv .
3. source bin/activate
4. pip3 install -r requirements.txt
5. python3 app/main.py

---------- Windows ----------
1. Open Terminal
2. python -m venv .
3. Scripts/activate
4. pip install -r requirements.txt
5. python app/main.py

"""

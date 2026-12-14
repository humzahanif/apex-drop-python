#!/usr/bin/env python3
"""APEX DROP - Python Edition. A top-down Battle Royale game."""
import sys
from src.game import Game

def main():
    try:
        game = Game()
        game.run()
    except KeyboardInterrupt:
        print("\n🎮 Thanks for playing APEX DROP!")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
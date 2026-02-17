import click
import os
import sys

# Add client directory to path so imports work from any working directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

@click.command()
def start():
    import resygrabber
    resygrabber.menu()

if __name__ == "__main__":
    start()

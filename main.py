# main.py
# Entry point of application

import pygame

from src.simulation.memory import MemoryGrid as SimMemoryGrid
from src.simulation.allocate import Simulation
from src.gui.rendering import MemoryGridGui as VisualGrid, InfoText
from src.gui import events


GRIDSIZE = 600 # pixels
BYTES_PER_ROW = 16


TOTAL_BYTES = BYTES_PER_ROW ** 2
CELL_SIZE = GRIDSIZE // BYTES_PER_ROW
GAP = 1

WINDOW_WIDTH = 1000 + (BYTES_PER_ROW * GAP)
WINDOW_HEIGHT = 80 + GRIDSIZE + (BYTES_PER_ROW * GAP)
WINDOW_TITLE = "Memory Simulation"


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)

    sim_memory = SimMemoryGrid(TOTAL_BYTES)
    simulation = Simulation(sim_memory)

    top_left = (40, 40)

    visual_grid = VisualGrid(
        screen=screen,
        total_bytes=TOTAL_BYTES,
        side_length=CELL_SIZE,
        bytes_per_row=BYTES_PER_ROW,
        top_left=top_left,
        gap=GAP,
    )
    
    info_text = InfoText(
        name="info_text",
        screen=screen,
        text="Hover over a byte to see its index. Click to select.",
        font=pygame.font.SysFont("monospace", 30, bold=True),
        color=pygame.Color("#FFFFFF"),
        top_left=(GRIDSIZE + 60, 40)
    )
    
    currently_selected = InfoText(
        name="currently_selected",
        screen=screen,
        text="Currently selected: None",
        font=pygame.font.SysFont("monospace", 18, bold=True),
        color=pygame.Color("#FFFFFF"),
        top_left=(GRIDSIZE + 60, WINDOW_HEIGHT - 40 - 22)
    )

    events.run(screen, visual_grid, simulation, info_text, currently_selected)


if __name__ == "__main__":
    main()

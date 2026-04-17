# src/gui/events.py
# Pygame event loop and keyboard-driven allocation controls


import pygame
from .rendering import MemoryGridGui as VisualGrid, InfoText
from ..simulation.allocate import Simulation
from src.gui.inputs import handle_input


def run(screen: pygame.Surface, visual_grid: VisualGrid, simulation: Simulation, info_text: InfoText, currently_selected: InfoText) -> None:
    """Main event loop. Blocks until the window is closed."""
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("monospace", 18)
    running = True
    
    visual_grid.set_info_text_object(info_text)
    visual_grid.set_simulation(simulation)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
        mouse_inputs = pygame.mouse.get_pressed()
        mouse_pos = pygame.mouse.get_pos()
        keyboard_inputs = pygame.key.get_pressed()
        
    
        screen.fill((18, 18, 18))
        visual_grid.refresh_colors()

        handle_input(mouse_pos, (mouse_inputs[0], mouse_inputs[2]), keyboard_inputs, currently_selected, visual_grid, simulation)

        visual_grid.render()
        info_text.render()
        currently_selected.render()
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

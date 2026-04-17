# src/gui/inputs.py
# Module responsible for handling user inputs and interactions

import glob

from src.gui.rendering import InfoText, MemoryGridGui
from src.simulation.allocate import Simulation
import tkinter
import tkinter.simpledialog
import pygame

_actions = ["alloc_int", "alloc_string", "alloc_int_array", "free_clicked"]

_q_pressed = False
_e_pressed = False

_mouse_1_down = False
_mouse_2_down = False

current_action_idx = 0

def _cycle_action(forward: bool) -> None:
    """Cycles through the available actions."""
    global current_action_idx
    if forward:
        current_action_idx = (current_action_idx + 1) % len(_actions)
    else:
        current_action_idx = (current_action_idx - 1) % len(_actions)

def handle_input(mouse_pos: tuple[int, int], mouse_clicked: tuple[bool, bool], keyboard_input: pygame.key.ScancodeWrapper, currently_selected: InfoText, visual_grid: MemoryGridGui, simulation: Simulation) -> None:
    """
    Handles user input from mouse and keyboard.
    - mouse_pos: Current position of the mouse cursor.
    - mouse_clicked: Tuple indicating the state of mouse buttons (left, right).
    - keyboard_input: Dictionary of currently pressed keys.
    - currently_selected: InfoText object to update with selected byte information.
    - visual_grid: MemoryGridGui object to interact with for hover and click events.
    - simulation: Simulation object to interact with for allocation and deallocation.
    """
    global _q_pressed, _e_pressed, _mouse_1_down, _mouse_2_down
    
    if keyboard_input[pygame.K_q] and not _q_pressed:
        _cycle_action(forward=False)
        _q_pressed = True
    elif not keyboard_input[pygame.K_q]:
        _q_pressed = False
    
    if keyboard_input[pygame.K_e] and not _e_pressed:
        _cycle_action(forward=True)
        _e_pressed = True
    elif not keyboard_input[pygame.K_e]:
        _e_pressed = False
        
    currently_selected.update_text(f"Current action: {_actions[current_action_idx]}")
    current_action = _actions[current_action_idx]
    
    visual_grid.check_hover(mouse_pos)
    if mouse_clicked[0] and not _mouse_1_down:  # Left mouse button
        visual_grid.check_click(mouse_pos)
        _mouse_1_down = True
    elif not mouse_clicked[0]:
        _mouse_1_down = False
    
    if mouse_clicked[1] and not _mouse_2_down:  # Right mouse button
        match current_action:
            case "alloc_int":
                value = _ask_for_int()
                if value is not None:
                    try:
                        simulation.store_int(value)
                    except Exception:
                        pass
            case "alloc_string":
                value = _ask_for_string()
                if value is not None:
                    try:
                        simulation.store_string(value)
                    except Exception:
                        pass
            case "alloc_int_array":
                int_array = _ask_for_int_array()
                if int_array is not None:
                    try:
                        simulation.store_int_array(int_array)
                    except Exception:
                        pass
            case "free_clicked":
                if visual_grid.selected_byte is not None:
                    alloc_info = simulation.get_alloc_info_from_byte_index(visual_grid.selected_byte)
                    if alloc_info is not None and alloc_info[1] != "empty":
                        start_index = alloc_info[0][0]
                        try:
                            simulation.free(start_index)
                            visual_grid._alloc_colors.pop(start_index, None)
                        except Exception:
                            pass
                    visual_grid.selected_byte = None
        _mouse_2_down = True
    elif not mouse_clicked[1]:
        _mouse_2_down = False
        
        
def _ask_for_int():
    """Opens a simple dialog to ask the user for an integer input."""
    root = tkinter.Tk()
    root.withdraw()  # Hide the main window
    user_input = tkinter.simpledialog.askinteger("Input", "Enter an integer:")
    root.destroy()
    return user_input

def _ask_for_string():
    """Opens a simple dialog to ask the user for a string input."""
    root = tkinter.Tk()
    root.withdraw()  # Hide the main window
    user_input = tkinter.simpledialog.askstring("Input", "Enter a string:")
    root.destroy()
    return user_input

def _ask_for_int_array():
    """Opens a simple dialog to ask the user for a comma-separated list of integers."""
    root = tkinter.Tk()
    root.withdraw()  # Hide the main window
    user_input = tkinter.simpledialog.askstring("Input", "Enter a comma-separated list of integers:")
    root.destroy()
    if user_input is not None:
        try:
            int_array = [int(x.strip()) for x in user_input.split(",")]
            return int_array
        except ValueError:
            return None
    return None
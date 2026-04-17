# src/gui/rendering.py
# Classes and functions to be rendered on screen

from typing import Literal

import pygame

_objects = []

class Renderable:
    def __init__(self, name: str, screen: pygame.Surface):
        self.name: str = name
        self.screen: pygame.Surface = screen
        _objects.append(self)
        
        self.rect: pygame.Rect | None = None
        self.color: pygame.Color | None = None
        self.surface: pygame.Surface | None = None
        
        self.border_radius: int = 0
        
    def __str__(self):
        return f"Renderable(name={self.name}, rect={self.rect}, color={self.color}, surface={self.surface})"
    
    def __repr__(self):
        return self.__str__()
        
    def set_border_radius(self, radius: int):
        """Set the border radius for rendering the object. This will only work if the object has a color and not an image."""
        if self.surface:
            raise ValueError("Cannot set border radius for an object with an image")
        if not self.color:
            raise ValueError("Cannot set border radius for an object without a color")
        self.border_radius = radius

    def render(self):
        if not self.rect:
            raise ValueError("Renderable object must have a rect to be rendered")
        
        if not self.color and not self.surface:
            raise ValueError("Renderable object must have either a color or an image to be rendered")

        if self.surface:
            self.screen.blit(self.surface, self.rect)
        elif self.color:
            pygame.draw.rect(surface=self.screen, color=self.color, rect=self.rect, border_radius=self.border_radius)
            
    def is_hovering(self, mouse_pos: tuple[int, int]) -> bool:
        """Check if the mouse is hovering over the object."""
        if not self.rect:
            raise ValueError("Renderable object must have a rect to check for hovering")
        return self.rect.collidepoint(mouse_pos)
    
    def is_clicked_on(self, mouse_pos: tuple[int, int], mouse_button: int) -> bool:
        """Check if the object is clicked. This will only return true if the mouse is hovering over the object and the specified mouse button is pressed."""
        if not self.rect:
            raise ValueError("Renderable object must have a rect to check for clicking")
        return self.is_hovering(mouse_pos) and pygame.mouse.get_pressed()[mouse_button]
    
    def destroy(self):
        """Remove the object from the list of renderable objects."""
        _objects.remove(self)
        
class InfoText(Renderable):
    def __init__(self, name: str, screen: pygame.Surface, text: str, font: pygame.font.Font, color: pygame.Color, top_left: tuple[int, int] = (0, 0)):
        super().__init__(name, screen)
        self.text = text
        self.font = font
        self.color = color
        self.top_left = top_left

    def render(self):
        lines = self.text.split('\n')
        line_height = self.font.get_linesize()
        for i, line in enumerate(lines):
            surf = self.font.render(line, True, self.color)
            self.screen.blit(surf, (self.top_left[0], self.top_left[1] + i * line_height))
    
    def update_text(self, new_text: str):
        self.text = new_text
        
class MemoryByte(Renderable):
    DEFAULT_EMPTY_COLOR = "#000000"
    DEFAULT_HOVER_COLOR = "#FFE600"
    def __init__(self, name: str, screen: pygame.Surface, size: int, top_left: tuple[int, int] = (0, 0), index: int = 0):
        super().__init__(name, screen)
        self.binary = b""
        self.size = size
        self.top_left = top_left
        self.index = index
        
        self.empty_color = "#000000"
        self.alloc_color: str | None = None
        self.hover_color: str | None = self.DEFAULT_HOVER_COLOR

        self.is_hovered = False
        
        self.info_text_signal = None
        
        
    def render(self):
        self.rect = pygame.Rect(self.top_left[0], self.top_left[1], self.size, self.size)
        if not self.color:
            self.set_empty()
        return super().render()
    
    def set_info_text_signal(self, signal_function: callable):
        """Set a function that will be called with the info text to be displayed when this byte is hovered."""
        self.info_text_signal = signal_function
    
    def return_to_default(self):
        self.empty_color = self.DEFAULT_EMPTY_COLOR
        self.hover_color = self.DEFAULT_HOVER_COLOR
    
    def set_empty_color(self, color_hex: str):
        self.empty_color = color_hex

    def set_empty(self):
        self.color = pygame.Color(self.empty_color)
        
    def on_hover(self):
        if not self.is_hovered:
            self.is_hovered = True
        else:
            return

        if self.hover_color:
            self.set_color(self.hover_color)

        if self.info_text_signal:
            self.info_text_signal(self.index, "hover")
        
    def on_unhover(self):
        if self.is_hovered:
            self.is_hovered = False
        else:
            return
        if self.alloc_color:
            self.set_color(self.alloc_color)
        else:
            self.set_empty()
        
    def on_click(self):
        if self.info_text_signal:
            self.info_text_signal(self.index, "click")
        
    def set_color(self, color_hex: str):
        self.color = pygame.Color(color_hex)
        
class MemoryGridGui:
    COLOR_MAP = {
        "int":  ("#1355A7", "#0080FF"),
        "char": ("#0D7A23", "#0DFF00"),
        "null": ("#A1160F", "#FF0800")
    }
    # (alloc_color, hover_color) per type
    
    def __init__(self, screen: pygame.Surface, total_bytes: int, side_length: int, bytes_per_row: int, top_left: tuple[int, int] = (0, 0), gap: int = 2):
        self.screen = screen
        self.total_bytes = total_bytes
        self.side_length = side_length
        self.bytes_per_row = bytes_per_row
        self.top_left = top_left
        self.gap = gap
        
        self.info_text_object: InfoText | None = None
        self.simulation = None
        self.selected_byte = None
        self._byte_labels: dict[int, str] = {}
        self._preview_font = None

        self.bytes: list[MemoryByte] = []
        self._setup_grid()

    def _setup_grid(self):
        """Initialize the flat list of MemoryByte objects arranged in a grid."""
        self.bytes.clear()
        for i in range(self.total_bytes):
            row = i // self.bytes_per_row
            col = i % self.bytes_per_row
            x = self.top_left[0] + col * (self.side_length + self.gap)
            y = self.top_left[1] + row * (self.side_length + self.gap)
            byte = MemoryByte(name=f"byte_{i}", screen=self.screen, size=self.side_length, top_left=(x, y), index=i)
            byte.rect = pygame.Rect(x, y, self.side_length, self.side_length)
            self.bytes.append(byte)

    def render(self):
        """Render all bytes in the grid."""
        for byte in self.bytes:
            byte.render()
        if self._byte_labels:
            if self._preview_font is None:
                self._preview_font = pygame.font.SysFont("monospace", max(8, self.side_length // 2), bold=True)
            for byte_idx, label in self._byte_labels.items():
                b = self.bytes[byte_idx]
                if b.rect is None:
                    continue
                surf = self._preview_font.render(label, True, (0, 0, 0))
                x = b.rect.x + (b.rect.width - surf.get_width()) // 2
                y = b.rect.y + (b.rect.height - surf.get_height()) // 2
                self.screen.blit(surf, (x, y))

    def check_hover(self, mouse_pos: tuple[int, int]):
        """Check if the mouse is hovering over any byte and update their state accordingly."""
        if self.selected_byte:
            return
        for byte in self.bytes:
            if byte.is_hovering(mouse_pos):
                byte.on_hover()
            else:
                byte.on_unhover()
                
    def check_click(self, mouse_pos: tuple[int, int]):
        """Check if any byte is clicked and update their state accordingly."""
        for byte in self.bytes:
            if byte.is_clicked_on(mouse_pos, 0):  # Left mouse button
                byte.on_click()
                byte.on_hover()
            else:
                byte.on_unhover()
                
    def set_info_text_object(self, info_text_object: InfoText):
        """Set the InfoText object that will be updated with byte information on hover."""
        self.info_text_object = info_text_object
        for byte in self.bytes:
            byte.set_info_text_signal(self.update_info_text)

    def set_simulation(self, simulation):
        """Link the simulation so the grid can read allocation and memory data."""
        self.simulation = simulation

    def refresh_colors(self):
        """Recolor bytes to match current simulation allocations."""
        if not self.simulation:
            return

        for byte in self.bytes:
            byte.alloc_color = None
            byte.hover_color = byte.DEFAULT_HOVER_COLOR
            byte.is_hovered = False
            byte.set_empty()

        self._byte_labels.clear()
        mem = self.simulation.memory_grid.memory_grid

        for i, byte in enumerate(self.bytes):
            info = self.simulation.get_byte_info(i)
            if info is None:
                continue
            v = mem[i]
            color_key = 'null' if (info['type'] == 'char' and v == 0) else info['type']
            alloc_color, hover_color = self.COLOR_MAP.get(color_key, ("#FFFFFF", "#FFFFFF"))
            byte.set_color(alloc_color)
            byte.alloc_color = alloc_color
            byte.hover_color = hover_color
            if info['type'] == 'char':
                self._byte_labels[i] = '\u2205' if v == 0 else (chr(v) if 32 <= v <= 126 else '?')
            elif info['type'] == 'int' and i == info['elem_start']:
                raw = bytes(mem[info['elem_start'] + k] for k in range(info['elem_size']))
                self._byte_labels[i] = str(int.from_bytes(raw, byteorder='little'))[:5]

        if self.selected_byte is not None:
            sel = self.bytes[self.selected_byte]
            sel.set_color(sel.hover_color)

    def _find_byte_info(self, byte_index: int):
        """Return allocation info for the byte at byte_index, or None if unallocated."""
        if not self.simulation:
            return None
        return self.simulation.get_byte_info(byte_index)

    def update_info_text(self, byte_index: int, event_type: Literal["hover", "click"]):
        """Update the info text based on the byte index and event type (hover or click)."""
        if not self.info_text_object:
            return

        if event_type == "click":
            if self.selected_byte == byte_index:
                self.selected_byte = None
            else:
                self.selected_byte = byte_index

        if event_type == "hover" and self.selected_byte is not None:
            return

        display_index = self.selected_byte if self.selected_byte is not None else byte_index

        lines = [f"addr: 0x{display_index:04X}"]

        if self.simulation:
            byte_val = self.simulation.memory_grid.memory_grid[display_index]
            lines.append(f"bin:  {byte_val:08b}")
            char_repr = chr(byte_val) if 32 <= byte_val <= 126 else '.'
            lines.append(f"char: '{char_repr}'")
            lines.append(f"int:  {byte_val}")

            info = self._find_byte_info(display_index)
            if info:
                lines.append(f"type: {info['type']}")
                if info['is_array']:
                    lines.append(f"arr:  #{info['array_idx']}, elem {info['elem_idx']}")
                    # Decode the whole array/string value
                    array = self.simulation.array_allocs[info['array_idx']]
                    if info['type'] == 'char':
                        raw = b''.join(
                            bytes([self.simulation.memory_grid.memory_grid[s + k] for k in range(sz)])
                            for s, sz, _ in array
                        )
                        text = raw.rstrip(b'\x00').decode('utf-8', errors='replace')
                        lines.append(f"str:  \"{text}\"")
                    elif info['type'] == 'int':
                        ints = []
                        for s, sz, _ in array:
                            raw_int = bytes(
                                self.simulation.memory_grid.memory_grid[s + k] for k in range(sz)
                            )
                            ints.append(int.from_bytes(raw_int, byteorder='little'))
                        lines.append(f"arr:  {ints}")
                else:
                    # Normal (non-array) allocation
                    start = info['elem_start']
                    size = info['elem_size']
                    raw = bytes(self.simulation.memory_grid.memory_grid[start + k] for k in range(size))
                    if info['type'] == 'int':
                        lines.append(f"val:  {int.from_bytes(raw, byteorder='little')}")
                    elif info['type'] == 'char':
                        lines.append(f"val:  '{raw.decode('utf-8', errors='replace')}'")
            else:
                lines.append("type: unallocated")
        else:
            lines.append(f"index: {display_index}")

        self.info_text_object.update_text('\n'.join(lines))
        

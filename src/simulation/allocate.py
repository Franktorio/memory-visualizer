# src/simulation/allocate.py
# Module responsible for allocating memory for objects in the simulation

from .memory import MemoryGrid

class Simulation:
    def __init__(self, memory_grid: MemoryGrid):
        self.memory_grid: MemoryGrid = memory_grid
        
        
        self.array_allocs: list[list[tuple[int, int, str]]] = []
        """
        self.array_allocs is a list of lists of tuples for each array or string allocated
        the structure is:
        self.array_allocs = [
            [(start_index, size, type), (start_index, size, type), (start_index, size, type)], # first array allocated
        ]
        the above example is for an array of length 3
        they are grouped together so they can be merged into a single block in the visualization, and so they can be freed together
        """
        
        self.normal_allocs: list[tuple[int, int, str]] = []
        """
        self.normal_allocs is a list of tuples for each normal allocation
        the structure is:
        self.normal_allocs = [
            (start_index, size, type)
        ]
        the above could be a single integer or character allocated
        they are separate from array_allocs because they are not part of a larger block and should be visualized and freed separately
        """
        
    def _int_to_bytes(self, value: int) -> bytes:
        """
        Converts an integer to a 4-byte representation.
        """
        return value.to_bytes(4, byteorder='little')
    
    def _char_to_bytes(self, value: str) -> bytes:
        """
        Converts a single character to a 1-byte representation.
        """
        return value.encode('utf-8')
    
    def allocate_int_array(self, size: int) -> int:
        """
        Allocates memory for an array of integers and returns the starting index.
        Returns:
        - The starting index of the allocated block in memory or -1 if allocation fails.
        Raises:
        - FragmentationError: If there is not enough contiguous memory to allocate the array.
        """
        byte_size = size * 4  # Each integer is 4 bytes
        start_index = self.memory_grid.allocate(byte_size)
        if start_index != -1:
            self.memory_grid.place_at(b'\x00' * byte_size, start_index)
            elements = [(start_index + i * 4, 4, 'int') for i in range(size)]
            self.array_allocs.append(elements)
        return start_index
    
    def allocate_char_array(self, size: int) -> int:
        """
        Allocates memory for an array of characters and returns the starting index.
        Returns:
        - The starting index of the allocated block in memory or -1 if allocation fails.
        Raises:
        - FragmentationError: If there is not enough contiguous memory to allocate the array.
        """
        byte_size = size  # Each character is 1 byte
        start_index = self.memory_grid.allocate(byte_size)
        if start_index != -1:
            elements = [(start_index + i, 1, 'char') for i in range(size)]
            self.array_allocs.append(elements)
        return start_index
    
    def free_memory(self, start_index: int):
        """
        Frees the block of memory starting at the given index.
        """
        self.free(start_index)
        
    def store_string(self, string: str) -> int:
        """
        Allocates memory for a string and stores it in memory. Returns the starting index.
        Returns:
        - The starting index of the allocated block in memory or -1 if allocation fails.
        Raises:
        - FragmentationError: If there is not enough contiguous memory to allocate the string.
        """
        byte_data = string.encode('utf-8')
        size = len(byte_data) + 1
        start_index = self.memory_grid.allocate(size)
        if start_index != -1:
            self.memory_grid.place_at(byte_data, start_index)
            self.memory_grid.place_at(b'\x00', start_index + len(byte_data))  # Null terminator
            elements = [(start_index + i, 1, 'char') for i in range(len(byte_data))]
            elements.append((start_index + len(byte_data), 1, 'char'))  # null terminator
            self.array_allocs.append(elements)
        return start_index

    def get_byte_info(self, byte_index: int):
        """Return allocation info for the byte at byte_index, or None if unallocated."""
        for arr_idx, array in enumerate(self.array_allocs):
            for elem_idx, (start, size, typ) in enumerate(array):
                if start <= byte_index < start + size:
                    return {
                        'type': typ,
                        'is_array': True,
                        'array_idx': arr_idx,
                        'elem_idx': elem_idx,
                        'elem_start': start,
                        'elem_size': size,
                    }
        for (start, size, typ) in self.normal_allocs:
            if start <= byte_index < start + size:
                return {
                    'type': typ,
                    'is_array': False,
                    'elem_start': start,
                    'elem_size': size,
                }
        return None

    def store_int_array(self, int_array: list[int]) -> int:
        """
        Allocates memory for an array of integers and stores it in memory. Returns the starting index.
        Returns:
        - The starting index of the allocated block in memory or -1 if allocation fails.
        Raises:
        - FragmentationError: If there is not enough contiguous memory to allocate the array.
        """
        byte_data = b''.join(self._int_to_bytes(i) for i in int_array)
        size = len(byte_data)
        start_index = self.memory_grid.allocate(size)
        if start_index != -1:
            self.memory_grid.place_at(byte_data, start_index)
            elements = [(start_index + i * 4, 4, 'int') for i in range(len(int_array))]
            self.array_allocs.append(elements)
        return start_index
    
    def store_int(self, value: int) -> int:
        """
        Allocates memory for a single integer and stores it in memory. Returns the starting index.
        Returns:
        - The starting index of the allocated block in memory or -1 if allocation fails.
        Raises:
        - FragmentationError: If there is not enough contiguous memory to allocate the integer.
        """
        byte_data = self._int_to_bytes(value)
        size = len(byte_data)
        start_index = self.memory_grid.allocate(size)
        if start_index != -1:
            self.memory_grid.place_at(byte_data, start_index)
            self.normal_allocs.append((start_index, 4, 'int'))
        return start_index

    def store_char(self, value: str) -> int:
        """
        Allocates memory for a single character and stores it in memory. Returns the starting index.
        Returns:
        - The starting index of the allocated block in memory or -1 if allocation fails.
        Raises:
        - FragmentationError: If there is not enough contiguous memory to allocate the character.
        """
        byte_data = self._char_to_bytes(value[0])
        start_index = self.memory_grid.allocate(1)
        if start_index != -1:
            self.memory_grid.place_at(byte_data, start_index)
            self.normal_allocs.append((start_index, 1, 'char'))
        return start_index

    def free(self, start_index: int):
        """
        Frees the block of memory starting at the given index and removes it from tracking lists.
        """
        self.memory_grid.free(start_index)
        self.normal_allocs = [
            entry for entry in self.normal_allocs if entry[0] != start_index
        ]
        self.array_allocs = [
            group for group in self.array_allocs if group[0][0] != start_index
        ]

    ###########################################################################
    #                         Address query methods                           #
    ###########################################################################
    
    def get_byte_at(self, index: int) -> int:
        """
        Returns the byte value at the given index in memory.
        """
        return self.memory_grid.memory_grid[index]
        

    def get_array_info_from_byte_index(self, byte_index: int) -> tuple[int, int, str] | None:
        """
        Given a byte index, returns the starting index, size, and type of the array it belongs to.
        Returns None if the byte index does not belong to any allocated array.
        """
        info = self.get_byte_info(byte_index)
        if info and info['is_array']:
            group = self.array_allocs[info['array_idx']]
            return (group[0][0], len(group) * group[0][1], group[0][2])
        return None

    def get_normal_alloc_info_from_byte_index(self, byte_index: int) -> tuple[int, int, str] | None:
        """
        Given a byte index, returns the starting index, size, and type of the normal allocation it belongs to.
        Returns None if the byte index does not belong to any allocated normal block.
        """
        info = self.get_byte_info(byte_index)
        if info and not info['is_array']:
            return (info['elem_start'], info['elem_size'], info['type'])
        return None

    def get_alloc_info_from_byte_index(self, byte_index: int) -> tuple[tuple[int, int, str], str] | tuple[list[tuple[int, int, str]], str] | None:
        """
        Given a byte index, returns the starting index, size, and type of the allocation it belongs to (array or normal).
        Returns None if the byte index does not belong to any allocated block.
        """
        info = self.get_byte_info(byte_index)
        if info and info['is_array']:
            return (self.get_array_info_from_byte_index(byte_index), "array")
        if info and not info['is_array']:
            return ((info['elem_start'], info['elem_size'], info['type']), "normal")
        return (self.get_byte_at(byte_index), "empty")
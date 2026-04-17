# src/simulation/memory.py
# Module responsible for simulating memory and its operations

_ALLOC_BLOCK_START = 1
_ALLOC_BLOCK_END = -1
_ALLOC_BLOCK_EMPTY = 0

class FragmentationError(Exception):
    """Custom exception for memory fragmentation issues."""
    pass

class MemoryGrid:
    def __init__(self, bytes_available: int):
        self.memory_grid: bytearray = bytearray(bytes_available)
        self.alloc_map: list[int] = [_ALLOC_BLOCK_EMPTY] * bytes_available  # Track allocated bytes
        self.alloc_dir: dict[int, int] = {}  # Map of starting index to size of allocated block
        
    def _find_free_block(self, size: int) -> int:
        """
        Loops through the allocation map until it finds a free block of the requested size. 
        Returns the starting index of the block or -1 if not found.
        """
        current_free_chain = 0
        _running_sum = 0
        for i in range(len(self.alloc_map)):
            if _running_sum == _ALLOC_BLOCK_EMPTY:
                current_free_chain += 1
                if current_free_chain >= size:
                    return i - size + 1
            else:
                current_free_chain = 0
            _running_sum += self.alloc_map[i]
        return _ALLOC_BLOCK_END
    
    def _mark_allocated(self, start_index: int, size: int):
        """
        Marks the specified block of memory as allocated in the allocation map.
        """
        self.alloc_map[start_index] = _ALLOC_BLOCK_START
        self.alloc_map[start_index + size - 1] = _ALLOC_BLOCK_END
        
        self.alloc_dir[start_index] = size
        
    def _mark_freed(self, start_index: int):
        """
        Marks the specified block of memory as free in the allocation map.
        """
        ending_index = self.alloc_dir[start_index]
        
        self.alloc_map[start_index] = _ALLOC_BLOCK_EMPTY
        self.alloc_map[start_index + ending_index - 1] = _ALLOC_BLOCK_EMPTY
        
        del self.alloc_dir[start_index]
    
    def allocate(self, size: int) -> int:
        """
        Allocates a block of memory for the given object and size. 
        Returns the starting index of the allocated block or -1 if allocation fails.
        """
        
        start_index = self._find_free_block(size)
        if start_index == -1:
            raise FragmentationError("Not enough contiguous memory available to allocate.")
        
        self._mark_allocated(start_index, size)
        return start_index

    def free(self, start_index: int):
        """
        Frees the block of memory starting at the given index.
        Does not clean the memory.
        """
        if self.alloc_map[start_index] != _ALLOC_BLOCK_START:
            raise ValueError("Invalid free operation: No allocated block at the given index.")
        
        self._mark_freed(start_index)
        
    def place_at(self, binary: bytes, start_index: int):
        """
        Places the given binary data at the specified index in memory.
        """
        print(f"Placing data at index {start_index}: {binary}")
        for i in range(len(binary)):
            self.memory_grid[start_index + i] = binary[i]
        
    def read_at(self, start_index: int, size: int) -> bytes:
        """
        Reads a block of memory starting at the given index and of the given size.
        Returns the bytes read from memory.
        """
        return bytes(self.memory_grid[start_index:start_index + size])
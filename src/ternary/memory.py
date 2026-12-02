"""Троичная память — хранилище тритов с адресацией."""
from .trit import Trit


class Memory:
    """Линейная троичная память.
    
    Хранит триты в списке, адресация целочисленная (0-based).
    """

    def __init__(self, size: int) -> None:
        if size <= 0:
            raise ValueError(f"Memory size must be positive, got {size}")
        self._cells = [Trit(0)] * size
        self._size = size

    @property
    def size(self) -> int:
        return self._size

    def read(self, address: int) -> Trit:
        """Чтение трита по адресу."""
        if not (0 <= address < self._size):
            raise IndexError(f"Address {address} out of range [0, {self._size})")
        return self._cells[address]

    def write(self, address: int, value: Trit) -> None:
        """Запись трита по адресу."""
        if not (0 <= address < self._size):
            raise IndexError(f"Address {address} out of range [0, {self._size})")
        self._cells[address] = value

    def clear(self) -> None:
        """Обнуление всей памяти."""
        self._cells = [Trit(0)] * self._size

    def dump(self, start: int = 0, end: int = None) -> str:
        """Дамп памяти в строку символов."""
        if end is None:
            end = self._size
        return "".join(self._cells[i].symbol() for i in range(start, min(end, self._size)))

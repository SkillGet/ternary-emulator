"""Троичная память — хранилище тритов с адресацией."""
from .trit import Trit


class Memory:
    """Линейная троичная память.

    Хранит триты в списке, адресация целочисленная (0-based).
    Поддержка многобитных слов через write_int/read_int.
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

    def dump(self, start: int = 0, end=None) -> str:
        """Дамп памяти в строку символов."""
        if end is None:
            end = self._size
        return "".join(self._cells[i].symbol() for i in range(start, min(end, self._size)))

    # --- Многобитные слова (целые числа) ---

    def _int_to_trits(self, value: int, n_trits: int) -> list[Trit]:
        """Конвертация целого числа в список из n_trits тритов (MSB first).
        
        Алгоритм: последовательное деление на 3 с учётом балансировки.
        Остаток 2 заменяется на -1 и увеличивает частное на 1.
        """
        trits = []
        remaining = value
        
        for _ in range(n_trits):
            remainder = remaining % 3
            
            if remainder == 2:
                remainder = -1
                remaining = (remaining + 1) // 3
            else:
                remaining = remaining // 3
                
            trits.append(Trit(remainder))
            
        # Разворачиваем, так как собирали LSB-first
        trits.reverse()
        return trits

    def _trits_to_int(self, trits: list[Trit]) -> int:
        """Конвертация списка тритов в целое число (MSB first)."""
        value = 0
        for t in trits:
            value = value * 3 + t.value
        return value

    def write_int(self, address: int, value: int, n_trits: int = 3) -> None:
        """Записать целое число как слово из n_trits тритов начиная с address."""
        if address + n_trits > self._size:
            raise IndexError(f"Not enough space at address {address} for {n_trits}-trit word")
        trits = self._int_to_trits(value, n_trits)
        for i, t in enumerate(trits):
            self._cells[address + i] = t

    def read_int(self, address: int, n_trits: int = 3) -> int:
        """Прочитать целое число из слова n_trits тритов начиная с address."""
        if address + n_trits > self._size:
            raise IndexError(f"Not enough space at address {address} for {n_trits}-trit word")
        trits = [self._cells[address + i] for i in range(n_trits)]
        return self._trits_to_int(trits)

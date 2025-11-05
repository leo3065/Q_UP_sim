import math
import itertools

from typing import Optional, Self, Iterator

class HexVec:
    """
    A vector for a hexagonal grid.
    Hexagonal grids can be represented in 3D coordinates (q, s, r) where q + s + r = 0.
    Direction: +q: East, +s: Northwest, +r: Southwest
    (0,0,0) is the center hexagon.
    """
    def __init__(self, q: Optional[int]=None, s: Optional[int]=None, r: Optional[int]=None):
        match (q, s, r):
            case (None, None, None):
                q = s = r = 0
            case (q, s, None) if q is not None and s is not None:
                r = - (q + s)
            case (q, None, r) if q is not None and r is not None:
                s = - (q + r)
            case (None, s, r) if s is not None and r is not None:
                q = - (s + r)
            case (q, s, r) if q is not None and s is not None and r is not None:
                if q + s + r != 0:
                    e = ValueError(f"Invalid hex vector coordinates ({q}, {s}, {r})")
                    e.add_note("q + s + r must equal 0.")
                    raise e
            case _:
                raise ValueError("Insufficient coordinates to determine hex vector.")
        self.q = q
        self.s = s
        self.r = r

    def __repr__(self):
        return f"{self.__class__.__name__}({self.q}, {self.s}, {self.r})"

    def __add__(self, other: object) -> Self:
        if isinstance(other, HexVec):
            return self.__class__(self.q + other.q, self.s + other.s, self.r + other.r)
        raise TypeError(f"unsupported operand type(s) for +: '{type(self).__name__}' and '{type(other).__name__}'")

    def __sub__(self, other: object) -> Self:
        if isinstance(other, HexVec):
            return self.__class__(self.q - other.q, self.s - other.s, self.r - other.r)
        raise TypeError(f"unsupported operand type(s) for -: '{type(self).__name__}' and '{type(other).__name__}'")

    def __mul__(self, scalar: object) -> Self:
        if isinstance(scalar, int):
            return self.__class__(self.q * scalar, self.s * scalar, self.r * scalar)
        raise TypeError(f"unsupported operand type(s) for *: '{type(self).__name__}' and '{type(scalar).__name__}'")

    def __abs__(self):
        return (abs(self.q) + abs(self.s) + abs(self.r)) // 2

    def distance(self, other: Self) -> int:
        """Compute the distance between this hex vector and another."""
        return abs(self - other)

    def to_tuple(self) -> tuple[int, int, int]:
        return (self.q, self.s, self.r)

    @classmethod
    def from_tuple(cls, coords: tuple[int, int, int]) -> Self:
        q, s, r = coords
        return cls(q, s, r)

    @classmethod
    def Zero(cls) -> Self:
        return cls(0, 0, 0)
    @classmethod
    def North(cls, length: int=1) -> Self:
        return cls(0, length, -length)
    @classmethod
    def South(cls, length: int=1) -> Self:
        return cls(0, -length, length)
    @classmethod
    def Northeast(cls, length: int=1) -> Self:
        return cls(length, 0, -length)
    @classmethod
    def Northwest(cls, length: int=1) -> Self:
        return cls(-length, length, 0)
    @classmethod
    def Southeast(cls, length: int=1) -> Self:
        return cls(length, -length, 0)
    @classmethod
    def Southwest(cls, length: int=1) -> Self:
        return cls(-length, 0, length)
    
    def neighbors(self) -> list[Self]:
        """Get the 6 neighboring hex vectors, from the North one and going clockwise."""
        return [
            self + self.North(),
            self + self.Northeast(),
            self + self.Southeast(),
            self + self.South(),
            self + self.Southwest(),
            self + self.Northwest(),
        ]

    def is_axial(self) -> bool:
        """Check if the hex vector is on an axial (q=0, s=0, or r=0)"""
        return self.q == 0 or self.s == 0 or self.r == 0
    
    def index_in_ring(self) -> int:
        """
        Get the index of this hex vector within its ring.
        The index of the North most hexagon in the ring is 0, and indices increase clockwise.
        """
        distance = abs(self)
        if distance == 0:
            return 0
        q, s, r = self.q, self.s, self.r
        if -r == distance:  # edge N->NE, going SE
            return q
        elif q == distance:  # edge NE->SE, going S
            return distance - s
        elif -s == distance:  # edge SE->S, going SW
            return distance * 2 + r
        elif r == distance:  # edge S->SW, going NW
            return distance * 3 - q
        elif -q == distance:  # edge SW->NW, going N
            return distance * 4 + s
        elif s == distance:  # edge NW->N, going NE
            return distance * 5 - r
        raise ValueError(f"({q}, {s}, {r}) is not in the ring {distance}")

    def cell_index(self) -> int:
        """
        Get the cell index for this hex vector in a hex grid layout.
        The index of the center hexagon is 0, and indices increase outward in rings.
        For each ring, we go from the North most one and proceed clockwise.
        """
        # Compute the distance from the center hexagon
        distance = abs(self)
        if distance == 0:
            return 0
        # Number of hexagons in all previous rings
        index = 3 * distance * (distance - 1) + 1
        return index + self.index_in_ring()

    def to_2d_coordinate(self, scale: float=1) -> tuple[float, float]:
        """Convert the hex vector to 2D coordinates. +X is East, +Y is North"""
        x = self.q * math.sqrt(3) / 2
        y = (self.s - self.r) / 2
        return (x * scale, y * scale)

    @classmethod
    def iter_line(cls, start: Self, direction: Self, length: int) -> Iterator[Self]:
        """Iterate over a line of hex vectors starting from `start`, going in `direction` for `length` steps."""
        for i in range(length):
            yield start + direction * i

    @classmethod
    def iter_ring_cell(cls, distance: int) -> Iterator[Self]:
        """
        Iterate over the cells in a ring at the given distance from the center,
        go from the North most one and proceed clockwise.
        """
        if distance < 0:
            return
        if distance == 0:
            yield cls.Zero()
            return

        # Start from the North most cell in the ring
        for i in range(distance):  # edge N->NE, going SE
            yield cls.North(distance) + cls.Southeast(i)
        for i in range(distance):  # edge NE->SE, going S
            yield cls.Northeast(distance) + cls.South(i)
        for i in range(distance):  # edge SE->S, going SW
            yield cls.Southeast(distance) + cls.Southwest(i)
        for i in range(distance):  # edge S->SW, going NW
            yield cls.South(distance) + cls.Northwest(i)
        for i in range(distance):  # edge SW->NW, going N
            yield cls.Southwest(distance) + cls.North(i)
        for i in range(distance):  # edge NW->N, going NE
            yield cls.Northwest(distance) + cls.Northeast(i)

    @classmethod
    def iter_cell(cls, distance: Optional[int]) -> Iterator[Self]:
        """
        Iterate over the cells in a ring at the given distance from the center.
        For each ring, go from the North most one and proceed clockwise.

        Iterate infinately if distance is None
        """
        distance_current = 0
        while distance is None or distance_current <= distance:
            for cell in cls.iter_ring_cell(distance_current):
                yield cell
            distance_current += 1

    @classmethod
    def from_cell_index(cls, index: int) -> Self:
        """Convert a cell index to a hex vector."""
        if index < 0:
            raise ValueError("Cell index can't be negative")
        if index == 0:
            return cls.Zero()
        # Find the ring the index is in
        distance = 0
        while True:
            cells_in_ring = 6 * distance if distance > 0 else 1
            if index < cells_in_ring:
                break
            index -= cells_in_ring
            distance += 1
        # Find the position within the ring
        return itertools.islice(cls.iter_ring_cell(distance), index, None).__next__()

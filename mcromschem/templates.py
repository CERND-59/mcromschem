import functools
import itertools
from typing import Callable, Generator, Sequence

from . import types


# -------------------------------        Data Protocols         -------------------------------

def from_file(file_name: str, density: int = 1) -> types.DataProtocol[list[bool]]:
    bits: list[bool] = []
    with open(file_name, mode="rb") as file:
        while (data := file.read(1)) != b"":
            byte = next(iter(data))
            for _ in itertools.repeat(None, 8):
                byte, bit = divmod(byte, 2)
                bits.append(bit == 1)
                if len(bits) == density:
                    yield bits
                    bits = []


# -------------------------------     Positionnal Protocols     -------------------------------

def add_coords(a: types.Coords, b: types.Coords) -> types.Coords:
    return tuple(c + d for c, d in zip(a, b))  # type: ignore[bad-return]


def mult_coords(a: types.Coords, b: int) -> types.Coords:
    return tuple(c * b for c in a)  # type: ignore[bad-return]


def _combinatoric_thingy(maxs: tuple[int, ...]) -> Generator[tuple[int, ...]]:
    if len(maxs) <= 0:
        yield tuple()
        return
    for first_elem in range(maxs[0]):
        for other_elems in _combinatoric_thingy(maxs[1:]):
            yield (first_elem,) + other_elems


"""
combinatoric_thingy((5, 3, 1)) -> (
    (0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (4, 0, 0),
    (0, 1, 0), (1, 1, 0), (2, 1, 0), (3, 1, 0), (4, 1, 0),
    (0, 2, 0), (1, 2, 0), (2, 2, 0), (3, 2, 0), (4, 2, 0),
    (0, 3, 0), (1, 3, 0), (2, 3, 0), (3, 3, 0), (4, 3, 0),
    (0, 0, 1), (1, 0, 1), (2, 0, 1), (3, 0, 1), (4, 0, 1),
    (0, 1, 1), (1, 1, 1), (2, 1, 1), (3, 1, 1), (4, 1, 1),
    (0, 2, 1), (1, 2, 1), (2, 2, 1), (3, 2, 1), (4, 2, 1),
    (0, 3, 1), (1, 3, 1), (2, 3, 1), (3, 3, 1), (4, 3, 1)
)
"""


def _offsets[PosData](repeats: Sequence[tuple[types.Coords, int, Sequence[PosData | None]]
                                      | tuple[types.Coords, int]]
                      ) -> Generator[tuple[types.Coords, list[PosData]]]:
    repeats_offsets: tuple[types.Coords] = tuple(repeat[0] for repeat in repeats)  # type: ignore[bad-assignment]
    repeats_amount: tuple[int, ...] = tuple(repeat[1] for repeat in repeats)  # type: ignore[bad-assignment]
    repeats_data: list[Sequence[PosData | None]] = [(repeat[2] if len(repeat) > 2 else [None])  # type: ignore[bad-assignment]
                                                    for repeat in repeats]

    for amounts in _combinatoric_thingy(repeats_amount):
        indiv_offsets: list[types.Coords] = [(0, 0, 0)] * len(repeats)
        data: list[PosData] = []
        for i, amount in enumerate(amounts):
            indiv_offsets[i] = mult_coords(repeats_offsets[i], amount)
            amount %= len(repeats_data[i])
            if repeats_data[i][amount] is not None:
                data.append(repeats_data[i][amount])

        yield functools.reduce(add_coords, indiv_offsets), data


def stack_pos[PosData](points: Sequence[types.Coords | tuple[types.Coords, PosData | None]]
                                      | types.Coords | tuple[types.Coords, PosData | None],
                       repeats: Sequence[tuple[types.Coords, int, Sequence[PosData | None]]
                                       | tuple[types.Coords, int]]
                       ) -> types.PosProtocol[Sequence[PosData]]:
    """
    Take positions and repeats and yields the positions stacked.

    :param points: A list of the points with their data to yield.
    :param repeats: A list of repeats of the form : `((x, y, z), amount, data`
        The last of the list is used first.
    :return: A generator yielding the points and the data together.
    """  # type: ignore[GrazieStyle]
    if len(points) > 0:
        if isinstance(points[0], int):
            points = [points]
    if len(points) > 1:
        if not isinstance(points[1], tuple):
            points = [points]
        elif not isinstance(points[1][0], int):  # type: ignore[unresolved-references]
            points = [points]
    points: Sequence[types.Coords | tuple[types.Coords, PosData | None]]
    points: list[tuple[types.Coords, PosData | None]] = \
        [(point, None) if isinstance(point[0], int) else point  # type: ignore[bad-assignment]
         for point in points]

    for offset, data in _offsets(repeats):
        for point in points:
            yield add_coords(point[0], offset), ([point[1]] if point[1] is not None else []) + data


# -------------------------------        Block Protocols        -------------------------------

def pos_as_metadata[FileData](func: Callable[[FileData], str]
                              ) -> types.BlockProtocol[FileData, Sequence[str]]:
    """Add the metadata sent by the `pos_protocol` in the "[…]" at the end of the block data.
    If there is no "[…]" present then the metadata gets discarded."""  # type: ignore[GrazieStyle]

    def wrapper(data: FileData, pos_data: Sequence[str]) -> str:
        assert isinstance(pos_data, Sequence), "`pos_data` should be a Sequence of str"
        block = func(data)
        if len(pos_data) == 0:
            return block
        assert isinstance(pos_data[0], str)
        if block[-1] == "]":
            block = block[:-1]
            pos_data = ", ".join(pos_data) + "]"
            if block[-1] == "[":
                return block + pos_data
            else:
                return block + ", " + pos_data
        else:
            return block

    return wrapper


def block_1bit(on: str, off: str) -> types.BlockProtocol[bool | Sequence[bool], Sequence[str]]:
    """Create a protocol sending 1 block per input bit."""

    @pos_as_metadata
    def block_gen(bit: bool | Sequence[bool]) -> str:
        if isinstance(bit, Sequence):
            assert len(bit) == 1, ("The data reiceived by block_1bit() should either be "  # type: ignore[GrazieStyle]
                                   "a boolean or a list with **ONE** boolean.")
            bit = bit[0]
        if bit:
            return on
        else:
            return off

    return block_gen


# -------------------------------       Saving Protocols        -------------------------------

def setblock_save(pos: tuple[int, int, int], block: str) -> None:
    """prints the schematic as a `/setblock` command"""
    print(f"/setblock ~{" ~".join(str(p) for p in pos)} {block}")

from typing import Callable, Iterable

type Coords                           = tuple[int, int, int]
type Block                            = str
type DataProtocol[FileData]           = Iterable[FileData]
type PosProtocol[PosData]             = Iterable[tuple[Coords, PosData]]
type BlockProtocol[FileData, PosData] = Callable[[FileData, PosData], Block]
type SaveProtocol                     = Callable[[Coords, Block], None]

from typing import Generator

from . import types


def _block_generator[FileData, PosData](data: types.DataProtocol[FileData],
                                        pos_protocol: types.PosProtocol[PosData],
                                        block_protocol: types.BlockProtocol[FileData, PosData]
                                        ) -> Generator[tuple[types.Coords, str]]:
    for data_chunk, pos_datas in zip(data, pos_protocol):
        result_pos = pos_datas[0]
        pos_additional_data = pos_datas[1]
        result_block = block_protocol(data_chunk, pos_additional_data)
        yield result_pos, result_block


def make_schem[FileData, PosData](data_protocol: types.DataProtocol[FileData],
                                  pos_protocol: types.PosProtocol[PosData],
                                  block_protocol: types.BlockProtocol[FileData, PosData],
                                  save_protocol: types.SaveProtocol) -> None:
    """
    A function to create a schematic corresponding to a ROM from some data.

    :param data_protocol: A generator yielding bytes.
    :param pos_protocol: A generator Yielding list of coordinates.
    :param block_protocol: A function taking bytes as an input and outputting a list of block,
        blocks are represented by a string like in `/setblock` commands.
    :param save_protocol: A function taking: coordinates and a block’s string representation as an input.
        It should then save/show the block data.
    """  # type: ignore[GrazieStyle]
    for position, block in _block_generator(data_protocol, pos_protocol, block_protocol):
        save_protocol(position, block)

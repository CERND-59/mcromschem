import pytest

from mcromschem import types, make_schem


class SaveProtocolTesting:
    def __init__(self):
        self.data: list[tuple[types.Coords, types.Block]] = []

    def set_block(self, pos: types.Coords, block: types.Block):
        self.data.append((pos, block))


def test_basic_call():
    save_protocol = SaveProtocolTesting()
    pos_protocol = [((0, 0, 0), "  "),
                    ((0, -2, 0), "abf"),
                    ((-1, 2, 3), ""),
                    ((10, 87, 32), "cde")]
    make_schem(data_protocol=[True, False, False, True],
               pos_protocol=pos_protocol,
               block_protocol=lambda b, l: ("1" if b else "0") + l,
               save_protocol=save_protocol.set_block)
    assert save_protocol.data == [((0, 0, 0), "1  "),
                                  ((0, -2, 0), "0abf"),
                                  ((-1, 2, 3), "0"),
                                  ((10, 87, 32), "1cde")]


def test_generators():
    save_protocol = SaveProtocolTesting()
    pos_protocol = (x for x in [((0, 0, 0), ""),
                                ((0, -2, 0), "a"),
                                ((-1, 2, 3), " "),
                                ((10, 87, 32), "b")])
    make_schem(data_protocol=(x for x in [True, False, False, True]),
               pos_protocol=pos_protocol,
               block_protocol=lambda b, l: ("1" if b else "0") + l,
               save_protocol=save_protocol.set_block)
    assert save_protocol.data == [((0, 0, 0), "1"),
                                  ((0, -2, 0), "0a"),
                                  ((-1, 2, 3), "0 "),
                                  ((10, 87, 32), "1b")]

import pytest

import mcromschem.templates as mctemplates


class TestBlock1Bit:
    def test_proper_data(self):
        protocol = mctemplates.block_1bit("minecraft:repeter[]", "minecraft:air")
        for on, off in [(True, False), ([True], [False])]:
            assert protocol(on, []) == "minecraft:repeter[]"
            assert protocol(off, []) == "minecraft:air"
            assert protocol(on, ["facing=south"]) == "minecraft:repeter[facing=south]"
            assert protocol(off, ["facing=south"]) == "minecraft:air"

    def test_multi_element_list_assertion(self):
        protocol = mctemplates.block_1bit("minecraft:repeter[]", "minecraft:air")
        for booleans in [[False, False], [False, True], [True, False], [True, True],
                         [False, False, False], [True, True, True]]:
            with pytest.raises(AssertionError) as excinfo:
                protocol(booleans, [])
            assert str(excinfo.value) == ("The data reiceived by block_1bit() should either be "  # type: ignore[GrazieStyle]
                                          "a boolean or a list with **ONE** boolean.")


class TestPosAsMetadata:
    def test_no_default_data(self):
        func = (lambda data: "a[]" if data else "b")
        new_func = mctemplates.pos_as_metadata(func)
        assert new_func(True, []) == "a[]"
        assert new_func(False, []) == "b"
        assert new_func(True, ["c", "d"]) == "a[c, d]"
        assert new_func(False, ["c", "d"]) == "b"

    def test_with_default_data(self):
        func = (lambda data: "a[c]" if data else "b[d]")
        new_func = mctemplates.pos_as_metadata(func)
        assert new_func(True, []) == "a[c]"
        assert new_func(False, []) == "b[d]"
        assert new_func(True, ["e", "f"]) == "a[c, e, f]"
        assert new_func(False, ["e", "f"]) == "b[d, e, f]"

class TestStackPos:
    def test(self):
        repeats = [((6, 0, -1), 4, ["one", "two", "three"]),
                   ((3, 2, 0), 2, ["off", "on"])]
        generator = mctemplates.stack_pos(points=[((0, 1, 0), "a"), (100, 1, 0)], repeats=repeats)
        assert list(generator) == [((0, 1, 0), ["a", "one", "off"]),
                                   ((100, 1, 0), ["one", "off"]),
                                   ((3, 3, 0), ["a", "one", "on"]),
                                   ((103, 3, 0), ["one", "on"]),
                                   ((6, 1, -1), ["a", "two", "off"]),
                                   ((106, 1, -1), ["two", "off"]),
                                   ((9, 3, -1), ["a", "two", "on"]),
                                   ((109, 3, -1), ["two", "on"]),
                                   ((12, 1, -2), ["a", "three", "off"]),
                                   ((112, 1, -2), ["three", "off"]),
                                   ((15, 3, -2), ["a", "three", "on"]),
                                   ((115, 3, -2), ["three", "on"]),
                                   ((18, 1, -3), ["a", "one", "off"]),
                                   ((118, 1, -3), ["one", "off"]),
                                   ((21, 3, -3), ["a", "one", "on"]),
                                   ((121, 3, -3), ["one", "on"])]

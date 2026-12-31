from itertools import chain

from mcromschem import make_schem
import mcromschem.templates as mctemplates
import mcschematic

repeats = [((0, 0, 2), 16),
          ((-2, 0, 0), 2, ["facing=east", "facing=west"]),
          ((-14, 0, 0), 8),
          ((-7, 0, 1), 2),
          ((0, -18, 0), 2),
          ((0, -2, 0), 8, ["delay=1", "delay=2", "delay=3", "delay=4"])]

schem = mcschematic.MCSchematic()
make_schem(data_protocol=mctemplates.from_file("test_data"),
           pos_protocol=chain(mctemplates.stack_pos(points=(-4, 0, 2),
                                                    repeats=repeats),
                              mctemplates.stack_pos(points=(-4, 0, 38),
                                                    repeats=repeats)),
           block_protocol=mctemplates.block_1bit("minecraft:repeater[]", "minecraft:purple_wool"),
           save_protocol=schem.setBlock)
           #save_protocol=mctemplates.setblock_save)
schem.save("", "Test", mcschematic.Version.JE_1_21_5)

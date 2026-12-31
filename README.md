<!--suppress GrazieStyle -->
# McRomSchem

## Presentation

**McRomSchem** is a Python library made to create ROM schematics for Minecraft computationnal devices.
It uses **dependency injection** for expandability. This way you can use it both with simple and complex ROMs.

## Tutorial

Here are the imports well use.
```python
from itertools import chain

from mcromschem import make_schem
import mcromschem.templates as mctemplates
import mcschematic
```
`mcschematic` is not necessary but will make the schematic file creation easier.
It is not included if you want to use it you should install it first.

To make a schematic you use the `make_schem()` function, it has 4 arguments:

- `data_protocol` A generator yielding some kind of data, which I’ll call `FileData`.

- `pos_protocol` A generator yielding a list of coordinates and data `((x, y, z), data)`, the data is of type `PosData`.

- `block_protocol` A function taking `FileData` from `dataprotocol` and some `PosData` from `pos_protocol` and returning a string representation of the block, like `"minecraft:repeter[delay=2, facing=west]"`.

- `save_protocol` A function taking a position `(x, y, z)` and a `block` and using them to make the schematic.

### `mctemplates`
There are some templates you can use in `mctemplates`, thay are easier to use in simple cases.
```import mcromschem.templates as mctemplates```

#### `mctemplates.from_file(filename, bit_density)`
A `data_protocol` reading a file and giving binary value in a list of lenght `bit_density`.

#### `mctemplates.stack_pos(points, repeats)`
Take some blocks `((x, y, z), data)` and some stacking patterns like `((x, y, z), amount, data)`.
It then yields the blocks while aplying the stacking patterns from last to first.
```python
mctemplates.stack_pos(points=(0, 10, -2),
                      repeats=[((0, 3, 0), 3),
                               ((2, 5, -1), 4, ["one", "two", "three"])])
```
It is normalised so `points=[((0, 10, -2), None)]`, `points=[(0, 10, -2)]` and `(0, 10, -2)` are equivalent.
And `repeats=[((0, 3, 0), 3, [None])]`, `repeats=[((0, 3, 0), 3, None)]` and `repeats=[((0, 3, 0), 3)]` are also equivalent.

```python
((0, 10, -2), ['one'])   # Starts with the point and the first data of the stacking n°2.
((2, 15, -3), ['two'])   # Move by the offset of the stacking n°2 and goes to the next value in the data.
((4, 20, -4), ['three']) # ...
((6, 25, -5), ['one'])   # No data remaining it goes back to the start of the data.
((0, 13, -2), ['one'])   # It then uses the stacking n°1, it doesn't have any data so no change in this.
((2, 18, -3), ['two'])   # .
((4, 23, -4), ['three']) # .
((6, 28, -5), ['one'])   # .
((0, 16, -2), ['one'])
((2, 21, -3), ['two'])
((4, 26, -4), ['three'])
((6, 31, -5), ['one'])
```

#### `@mctemplates.pos_as_metadata`
Add the metadata sent by the `pos_protocol` in the `"[…]"` at the end of the block data. If there is no `"[…]"` present then the metadata gets discarded.

#### `mctemplates.block_1bit(on, off, bytes_density)`
A protocol sending 1 block, if the bit is True it sends the `on` block else it sends the `off` block.
It also adds the metadata with `@mctemplates.pos_as_metadata`.

#### `mctemplates.setblock_save`
A protocol printing the blocks as `/setblock` commands.

### Making a `.schem` file
```python
from mcromschem import make_schem
import mcschematic

schem = mcschematic.MCSchematic()
make_schem(...,
           save_protocol=schem.setBlock)  # type: ignore[argument-list]
schem.save(folder_name, file_name, version)
```

### Example:
Here is an example to create `Test.schem` for the Bat-PU2 from the file `test_data`.
```python
from itertools import chain

from mcromschem import make_schem
import mcromschem.templates as mctemplates
import mcschematic

repeats = [((0, 0, 2), 16),
          ((-2, 0, 0), 2, ["facing=east", "facing=west"]),
          ((-14, 0, 0), 8),
          ((-7, 0, 1), 2),
          ((0, -18, 0), 2),
          ((0, -2, 0), 8)]

schem = mcschematic.MCSchematic()
make_schem(data_protocol=mctemplates.from_file("test_data"),
           pos_protocol=chain(mctemplates.stack_pos(points=(-4, 0, 2),
                                                    repeats=repeats),
                              mctemplates.stack_pos(points=(-4, 0, 38),
                                                    repeats=repeats)),
           block_protocol=mctemplates.block_1bit("minecraft:repeater[]", "minecraft:purple_wool"),
           save_protocol=schem.setBlock)
schem.save("", "Test", mcschematic.Version.JE_1_21_5)
```

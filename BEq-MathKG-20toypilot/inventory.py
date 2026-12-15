from pilot import *
out=Path(sys.argv[1]).resolve()
class Inventory(Kernel):
    def __init__(self):
        self.directory=out
        self.project=HERE.parent/'mathlib4'
        self.prefix=['lake','env','lean']
names=mathlib_names(Inventory())
print(len(names or []))
if names:
    (out/'raw/names.txt').write_text('\n'.join(sorted(names)))

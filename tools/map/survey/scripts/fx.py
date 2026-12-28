"""fx.py id ... : municipal facts per building, one short line"""
import sys
from q import B, show
D={b['id']:b for b in B}
for a in sys.argv[1:]:
    b=D.get(int(a)); show(b) if b else print(a,'unknown')

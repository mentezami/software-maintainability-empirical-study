from measure import score
import math
a=score(b'class A{}')
assert a[1:6]==(1,4,4,1,8.0)
assert math.isclose(a[6],171-5.2*math.log(8)-0.23)
assert score(b'class A{ /* hello */ } // c')[0]==a[0]
assert score(b'class A{\n}')[0]==a[0]
assert score(b'class A{int a;}')[0]!=a[0]
assert score(b'class A{int f(int n){if(n>2 && n<5) return 1;return n>9?2:3;}}')[4]==4
assert score(b'class A{String s="if";}')[4]==1
assert score(b'class A {')[7]==1
print('Parser checks passed')

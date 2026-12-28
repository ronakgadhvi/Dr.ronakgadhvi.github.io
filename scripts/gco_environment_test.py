import numpy as np
from gco_environment_extract import accumulate,row_hectares,CLASSES
lab=np.array([[1,1,2,0],[1,2,2,3]],dtype=np.uint16)
over=np.array([[1,2,1,0],[1,1,1,1]],dtype=np.uint16)
cl=np.array([[40,10,95,10],[0,40,40,10]],dtype=np.uint8)
area,known,unknown,overlapping=accumulate(lab,over,cl,np.array([0.8,0.7]),3)
assert overlapping==1
assert known.tolist()==[0,1,3,1] and unknown.tolist()==[0,1,0,0]
assert abs(area[1,CLASSES.index(40)]-.8)<1e-10 and area[1,CLASSES.index(10)]==0
assert abs(area[2,CLASSES.index(95)]-.8)<1e-10
assert abs(area[2,CLASSES.index(40)]-1.4)<1e-10
assert abs(area[3,CLASSES.index(10)]-.7)<1e-10
r=row_hectares(24,3);assert all(.7<x<.9 for x in r) and r[2]>r[0]
print('Spatial accounting test passed: shared centres excluded, unknown classes not mislabelled, row-area weighting verified.')

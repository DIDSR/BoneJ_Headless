#@ CommandService cs
#@ DatasetIOService io
#@ UIService ui
#@ ConvertService convertService
#@ Context ctxt

#@ String image
#@ String skeleton_tif
#@ String table_csv
#@ String outputdir
#@ String pruneCycleMethod
#@ String pruneEnds
#@ String excludeRoi
#@ String calculateShortestPaths
#@ String verbose
#@ String displaySkeletons

from ij import IJ
import csv
from math import floor
import os


from net.imagej import ImgPlus
from net.imagej import Dataset
from net.imagej.axis import Axes
from net.imglib2.img import Img
from net.imagej import DefaultDataset
import ij.ImagePlus;
from io.scif.img import ImgOpener
from org.bonej.utilities import SharedTable
from ij import ImagePlus
from ij.io import FileSaver

#Open image from Paths 

outputdir

IJ.run("Clear BoneJ results");
# Current BoneJ2 wrappers want a Dataset (`inputDataset`) and have to be run with
# process=True, otherwise the input never gets assigned and run() fails. IJ.open
# keeps the NRRD's voxel size and ConvertService carries it over to the Dataset.
# Arguments arrive as strings, so they're converted to the types BoneJ expects.
IJ.open(image)
imp = IJ.getImage()
dataset = convertService.convert(imp, Dataset)

wrapper = cs.run("org.bonej.wrapperPlugins.AnalyseSkeletonWrapper", True,
    ["inputDataset", dataset, "pruneCycleMethod", pruneCycleMethod, "pruneEnds", pruneEnds == "True", "excludeRoi", excludeRoi == "True",
     "calculateShortestPaths", calculateShortestPaths == "True", "verbose", verbose == "True", "displaySkeletons", displaySkeletons == "True"])
wrapperInstance = wrapper.get()
# There's no `skeleton` output anymore. The tagged skeleton is `taggedImage`, and
# it's only set when displaySkeletons is true. It's saved where
# BoneJ_Module_Secondary.Analyze_Skeleton looks for it (the old name used an
# undefined NAME).
skeleton = wrapperInstance.getOutput("taggedImage")
if skeleton is not None:
    io.save(skeleton, outputdir + "skeleton.tif")

# repr instead of str for floats: Jython's str() only keeps 12 significant
# digits, so values were being rounded on the way out. Everything else stays
# str() so strings don't pick up quotes.
def cell(value):
    return repr(value) if isinstance(value, float) else str(value)

table = SharedTable.getTable()
print(table)

f = open(outputdir+"table.csv", 'wb')
f.write('\n')
f.write("rowname,")

for j in range(0,len(table[0])):
	f.write(table.getRowHeader(j)+",")
		
f.write('\n')

for i in range(0,len(table)):
	f.write(table.getColumnHeader(i)+",")
	for j in range(0,len(table[i])):
		f.write(cell(table[i][j])+",")
	f.write('\n')
f.close()
			

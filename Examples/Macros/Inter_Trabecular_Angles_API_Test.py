#@ CommandService cs
#@ DatasetIOService io
#@ UIService ui
#@ ConvertService convertService
#@ Context ctxt
#@ String image
#@ String table_csv
#@ String outputdir
#@ String iteratePruning
#@ String minimumValence
#@ String maximumValence
#@ String minimumTrabecularLength
#@ String marginCutOff
#@ String useClusters
#@ String printCentroids
#@ String printCulledEdgePercentages
#@ String showSkeleton
#@ String skeleton_tif

from ij import IJ
import csv
from math import floor
import os
import org.scijava.ui.UIService;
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

#Open image from path 
outputdir

IJ.run("Clear BoneJ results");
# Current BoneJ2 wrappers want a Dataset (`inputDataset`) and have to be run with
# process=True, otherwise the input never gets assigned and run() fails. IJ.open
# keeps the NRRD's voxel size and ConvertService carries it over to the Dataset.
# Arguments arrive as strings, so they're converted to the types BoneJ expects.
IJ.open(image)
imp = IJ.getImage()
dataset = convertService.convert(imp, Dataset)

wrapper = cs.run("org.bonej.wrapperPlugins.IntertrabecularAngleWrapper", True,
    ["inputDataset", dataset, "iteratePruning", iteratePruning == "True", "useClusters", useClusters == "True",
     "printCentroids", printCentroids == "True", "printCulledEdgePercentages", printCulledEdgePercentages == "True",
     "minimumValence", int(minimumValence), "maximumValence", int(maximumValence),
     "minimumTrabecularLength", float(minimumTrabecularLength), "marginCutOff", int(marginCutOff),
     "showSkeleton", showSkeleton == "True"])
wrapperInstance = wrapper.get()
skeleton = wrapperInstance.getOutput("skeletonDataset")
if skeleton is not None:
    io.save(skeleton, outputdir + "skeleton.tif")

# repr instead of str for floats: Jython's str() only keeps 12 significant
# digits, so values were being rounded on the way out. Everything else stays
# str() so strings don't pick up quotes.
def cell(value):
    return repr(value) if isinstance(value, float) else str(value)

table = SharedTable.getTable()
# print(table)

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
			


# @CommandService cs
#@ DatasetIOService io
#@ UIService ui
#@ ConvertService convertService
# @Context ctxt
#@ String outputdir

#@ String image
#@ String table_csv
from ij import IJ
from net.imglib2.img import ImagePlusAdapter
import csv

#Prevents unicode error 
import sys
reload(sys)
sys.setdefaultencoding('utf-8')

from net.imagej import ImgPlus
from net.imagej import Dataset
from net.imagej.axis import Axes
from net.imglib2.img import Img

from net.imagej import DefaultDataset
import ij.ImagePlus;
from io.scif.img import ImgOpener
from org.bonej.utilities import SharedTable
from ij import ImagePlus
import net.imagej.ImgPlus;
from ij.io import FileSaver


#Open image from path 
outputdir

IJ.run("Clear BoneJ results");
# Current BoneJ2 wrappers want a Dataset (`inputDataset`) and have to be run with
# process=True, otherwise the input never gets assigned and run() fails. IJ.open
# keeps the NRRD's voxel size and ConvertService carries it over to the Dataset.
IJ.open(image)
imp = IJ.getImage()
dataset = convertService.convert(imp, Dataset)

# Purify first, like before, so there's one foreground and one background
# particle, which Connectivity's Euler-characteristic method assumes.
# ConnectivityWrapper was removed in BoneJ 7.2.0; org.bonej.plugins.Connectivity
# replaced it and reports Euler ch., Δ(χ), Connectivity and Conn.D.
# showPerformance is set so a value saved from an earlier run doesn't add
# Purify's timing rows to this table.
purify = cs.run("org.bonej.plugins.Purify", True, ["inputDataset", dataset, "makeCopy", True, "showPerformance", False]).get()
purified = purify.getOutput("outputDataset")
if purified is None:
    raise RuntimeError("Purify produced no image (see BoneJ's log above)")
# Connectivity takes inputImagePlus or inputDataset and uses the ImagePlus when
# both are set. Passing only the Dataset let imagej-legacy's
# ActiveImagePlusPreprocessor fill inputImagePlus with the open, unpurified
# image, and that's what got measured. So the purified image goes in as the
# ImagePlus.
wrapper = cs.run("org.bonej.plugins.Connectivity", True, ["inputImagePlus", convertService.convert(purified, ImagePlus)])
wrapperInstance = wrapper.get()

#Save results to csv file 
# repr instead of str for floats: Jython's str() only keeps 12 significant
# digits, so values were being rounded on the way out. Everything else stays
# str() so strings don't pick up quotes.
def cell(value):
    return repr(value) if isinstance(value, float) else str(value)

table =SharedTable.getTable()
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


			

			

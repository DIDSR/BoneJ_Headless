# @CommandService cs
#@ DatasetIOService io
#@ UIService ui
#@ ConvertService convertService
# @Context ctxt


#@ String image
#@ String table_csv
#@ String outputdir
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

IJ.run("Clear BoneJ results");
# Current BoneJ2 wrappers want a Dataset (`inputDataset`) and have to be run with
# process=True, otherwise the input never gets assigned and run() fails. IJ.open
# keeps the NRRD's voxel size and ConvertService carries it over to the Dataset.
IJ.open(image)
imp = IJ.getImage()
dataset = convertService.convert(imp, Dataset)

# Inputs the Python side doesn't expose are set to BoneJ's defaults. Otherwise
# SciJava fills them with whatever was saved from an earlier run (including the
# GUI), which can change the numbers.
# stlDirectory is passed too. With exportSTL alone, the command came back
# canceled headless, with no message and an empty table.
wrapper = cs.run("org.bonej.wrapperPlugins.SurfaceAreaWrapper", True, ["inputDataset", dataset, "exportSTL", False, "stlDirectory", None])
wrapperInstance = wrapper.get()


# repr instead of str for floats: Jython's str() only keeps 12 significant
# digits, so values were being rounded on the way out. Everything else stays
# str() so strings don't pick up quotes.
def cell(value):
    return repr(value) if isinstance(value, float) else str(value)

table =SharedTable.getTable()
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
			



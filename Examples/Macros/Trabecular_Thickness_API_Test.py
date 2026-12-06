#@CommandService cs
#@ DatasetIOService io
#@ UIService ui
#@ ConvertService convertService
#@Context ctxt

#@ String image
#@ String thickness_tif
#@ String table_csv
#@ String showMaps
#@ String maskArtefacts
#@ String outputdir
from ij import IJ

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
#Prevents unicode error 
import sys
reload(sys)
sys.setdefaultencoding('utf-8')
#Open image from path 
outputdir

# Same call as Trabecular_Separation_API_Test.py, which uses the same wrapper:
# current BoneJ2 wants a Dataset (`inputDataset`) and process=True, otherwise the
# input never gets assigned and run() fails.
IJ.run("Clear BoneJ results");
IJ.open(image)
imp = IJ.getImage()
dataset = convertService.convert(imp, Dataset)

wrapper = cs.run("org.bonej.wrapperPlugins.ThicknessWrapper", True,
    ["inputDataset", dataset, "mapChoice", "Trabecular thickness", "showMaps", showMaps == "True", "maskArtefacts", maskArtefacts == "True"])
wrapperInstance = wrapper.get()
# trabecularMap is a Dataset, so it is saved with DatasetIOService (io.save).
thickness_tif = wrapperInstance.getOutput("trabecularMap")
if thickness_tif is not None:
    io.save(thickness_tif, outputdir + "thickness.tif")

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
			

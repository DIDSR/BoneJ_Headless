#@ CommandService cs
#@ DatasetIOService io
#@ UIService ui
#@ ConvertService convertService
#@ Context ctxt


#@ String image
#@ String table_csv
#@ String img_ef_tif
#@ String img_volume_tif
#@ String img_id_tif
#@ String (value='') img_a_tif
#@ String img_b_tif
#@ String img_c_tif
#@ String img_ab_tif
#@ String img_bc_tif
#@ String img_seed_points_tif
#@ String img_flinn_peak_plot_tif
#@ String img_unweighted_flinn_plot_tif
#@ String nVectors 
#@ String vectorIncrement
#@ String skipRatio
#@ String contactSensitivity
#@ String maxIterations
#@ String maxDrift
#@ String runs
#@ String distanceThreshold
#@ String seedOnDistanceRidge
#@ String seedOnTopologyPreserving
#@ String showFlinnPlots 
#@ String showConvergence 
#@ String showSecondaryImages
#@ String outputdir


from ij import IJ
from net.imglib2.img import ImagePlusAdapter
import csv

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
from net.imglib2.img.display.imagej import ImageJFunctions
 
outputdir
IJ.run("Clear BoneJ results");
# Current BoneJ2 wrappers want a Dataset (`inputDataset`) and have to be run with
# process=True, otherwise the input never gets assigned and run() fails. IJ.open
# keeps the NRRD's voxel size and ConvertService carries it over to the Dataset.
# Arguments arrive as strings, so they're converted to the types BoneJ expects.
IJ.open(image)
imp = IJ.getImage()
dataset = convertService.convert(imp, Dataset)

# Inputs the Python side doesn't expose are set to BoneJ's defaults. Otherwise
# SciJava fills them with whatever was saved from an earlier run (including the
# GUI), which can change the numbers.
wrapper = cs.run("org.bonej.wrapperPlugins.EllipsoidFactorWrapper", True,
    ["inputDataset", dataset, "nVectors", int(nVectors), "vectorIncrement", float(vectorIncrement), "skipRatio", int(skipRatio),
     "contactSensitivity", int(contactSensitivity), "maxIterations", int(maxIterations), "maxDrift", float(maxDrift), "runs", int(runs),
     "seedOnDistanceRidge", seedOnDistanceRidge == "True", "distanceThreshold", float(distanceThreshold),
     "seedOnTopologyPreserving", seedOnTopologyPreserving == "True", "showFlinnPlots", showFlinnPlots == "True",
     "showConvergence", showConvergence == "True", "showSecondaryImages", showSecondaryImages == "True",
     "weightedAverageN", 1])
wrapperInstance = wrapper.get()

# The output list changes with the flags (see EllipsoidFactorOutputGenerator):
# EF always, the volume image only with showSecondaryImages, the two Flinn plots
# with showFlinnPlots, then ID, a, b, c, a/b and b/c with showSecondaryImages.
# Fixed indices were grabbing the wrong images, so the names follow the flags.
names = ["img_ef"]
if showSecondaryImages == "True":
    names.append("img_volume")
if showFlinnPlots == "True":
    names += ["img_unweighted_flinn_plot", "img_flinn_peak_plot"]
if showSecondaryImages == "True":
    names += ["img_id", "img_a", "img_b", "img_c", "img_ab", "img_bc"]
outputs = wrapperInstance.getOutput("ellipsoidFactorOutputImages")
if outputs is None:
    # BoneJ cancels with no outputs when it can't find any ellipsoids (its log says so).
    raise RuntimeError("Ellipsoid Factor produced no output images (see BoneJ's log above)")
if outputs.size() != len(names):
    raise RuntimeError("Ellipsoid Factor returned %d images, expected %d (%s)" % (outputs.size(), len(names), ", ".join(names)))
for k in range(outputs.size()):
    output = outputs.get(k)
    if output.dimensionIndex(Axes.X) < 0:
        # The Flinn plots have b/c and a/b axes instead of X and Y, which SCIFIO's
        # TIFF writer can't handle (the unweighted one is also 1-bit), so they're
        # saved through an ImagePlus.
        IJ.saveAsTiff(ImageJFunctions.wrap(output, names[k]), outputdir + names[k] + ".tif")
    else:
        io.save(output, outputdir + names[k] + ".tif")

# repr instead of str for floats: Jython's str() only keeps 12 significant
# digits, so values were being rounded on the way out. Everything else stays
# str() so strings don't pick up quotes.
def cell(value):
    return repr(value) if isinstance(value, float) else str(value)

table =SharedTable.getTable()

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
			
print(table)

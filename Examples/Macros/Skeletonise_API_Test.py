# @CommandService cs
#@ DatasetIOService io
#@ UIService ui
#@ ConvertService convertService
# @Context ctxt

#@ String image
#@ String skeleton_tif
#@ String outputdir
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

#Open image from path 

outputdir

IJ.run("Clear BoneJ results");
# Current BoneJ2 wrappers want a Dataset (`inputDataset`) and have to be run with
# process=True, otherwise the input never gets assigned and run() fails. IJ.open
# keeps the NRRD's voxel size and ConvertService carries it over to the Dataset.
IJ.open(image)
imp = IJ.getImage()
dataset = convertService.convert(imp, Dataset)

wrapper = cs.run("org.bonej.wrapperPlugins.SkeletoniseWrapper", True, ["inputDataset", dataset])
wrapperInstance = wrapper.get()
# The output is skeletonDataset in current BoneJ2. It is saved where
# BoneJ_Module_Secondary.Skeletonise reads it (the old name used an undefined NAME).
skeleton_tif = wrapperInstance.getOutput("skeletonDataset")
if skeleton_tif is not None:
    io.save(skeleton_tif, outputdir + "skeleton.tif")

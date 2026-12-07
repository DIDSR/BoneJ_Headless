#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Jun 10 15:01:19 2022

@author: sriharsha.marupudi
"""

import numpy as np
import nrrd
import csv 
import os
import subprocess 
from glob import glob
import tempfile 
import sys 
import matplotlib.pyplot as plt 
import tifffile as tiff
from contextlib import contextmanager
import sys, os


def _run_fiji_and_check(fiji_cmd, expected_path):
    """Run Fiji and raise with Fiji's own output if expected_path was not written.

    See _run_fiji_and_read_table in BoneJ_Module.py.
    """
    result = subprocess.run(fiji_cmd, shell=True, capture_output=True, text=True)
    if not os.path.exists(expected_path):
        raise RuntimeError(
            "Fiji did not produce {} (exit code {}).\n"
            "--- Fiji stdout (last 4000 chars) ---\n{}\n"
            "--- Fiji stderr (last 4000 chars) ---\n{}".format(
                expected_path, result.returncode, result.stdout[-4000:], result.stderr[-4000:]
            )
        )
    return result


def _run_fiji_and_read_table(fiji_cmd, table_csv_path):
    result = _run_fiji_and_check(fiji_cmd, table_csv_path)
    with open(table_csv_path, "r", encoding='utf-8') as file:
        reader = csv.reader(file)
        metric_dict = {row[0]: row[1:] for row in reader if row and row[0]}
    clean = {key: value[0].strip('"') for key, value in metric_dict.items()}
    # See _run_fiji_and_read_table in BoneJ_Module.py.
    if len(clean) <= 1:
        raise RuntimeError(
            "Fiji wrote {} but it holds no measurements (exit code {}).\n"
            "--- Fiji stdout (last 4000 chars) ---\n{}\n"
            "--- Fiji stderr (last 4000 chars) ---\n{}".format(
                table_csv_path, result.returncode, result.stdout[-4000:], result.stderr[-4000:]
            )
        )
    return clean


def Fractal_Dimension(array,voxel_size,fiji_path,startBoxSize,smallestBoxSize,scaleFactor,autoParam):

    if not isinstance(array, np.ndarray) or array.dtype != np.uint8:
        print("Error: The input array is not an 8-bit array.")
        return
    
    unique_values = np.unique(array)
    if len(unique_values) != 2 or 0 not in unique_values or 255 not in unique_values:
        print("Error: The input array is not a binary array.")
        return    
    startBoxSize = str(startBoxSize)
    smallestBoxSize=str(smallestBoxSize)
    scaleFactor=str(scaleFactor)
    autoParam=str(autoParam)
    
    tempdir = tempfile.TemporaryDirectory()
    data1_nrrd = os.path.join(tempdir.name, "img.nrrd")
    table_csv = os.path.join(tempdir.name,"table.csv")
    outputdir = os.path.join(tempdir.name, "outputdir")
    macro_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "Macros/Fractal_Dimension_API_Test.py"))
    

    # save to temporary directory
    header = {'units': ['um', 'um', 'um'],'spacings': voxel_size}

    nrrd.write(data1_nrrd,array,header)
    #
    
    fiji_cmd = "".join([fiji_path, " --ij2", " --headless", " --run", " "+macro_file, 
                     " \'image="+"\""+data1_nrrd+"\"", ", startBoxSize="+"\""+startBoxSize+"\"",\
                     ", outputdir="+"\""+outputdir+"\"",
                     ", smallestBoxSize="+"\""+smallestBoxSize+"\"",
                     ", scaleFactor="+"\""+scaleFactor+"\"",
                     ", autoParam="+"\""+autoParam+"\"",
                     ", table_csv="+"\""+table_csv+"\""+"\'"])

    clean_metric_dict = _run_fiji_and_read_table(fiji_cmd, outputdir + "table.csv")
    for idx, (key, value) in enumerate(clean_metric_dict.items()):
        if idx == 0:
            continue
        print(key + ":", value)

    return clean_metric_dict

def Surface_Area(array,voxel_size,fiji_path):

    if not isinstance(array, np.ndarray) or array.dtype != np.uint8:
        print("Error: The input array is not an 8-bit array.")
        return
    
    unique_values = np.unique(array)
    if len(unique_values) != 2 or 0 not in unique_values or 255 not in unique_values:
        print("Error: The input array is not a binary array.")
        return    
    tempdir = tempfile.TemporaryDirectory()
    data1_nrrd = os.path.join(tempdir.name, "img.nrrd")
    table_csv = os.path.join(tempdir.name,"table.csv")
    outputdir = os.path.join(tempdir.name, "outputdir")
    macro_file = os.path.abspath(os.path.join(os.path.dirname(__file__),"Macros/Surface_Area_API_Test.py"))

    
    # save to temporary directory
    header = {'units': ['um', 'um', 'um'],'spacings': voxel_size}

    nrrd.write(data1_nrrd,array,header)

    
    fiji_cmd = "".join([fiji_path, " --ij2", " --headless", " --run", " "+macro_file, 
                     " \'image="+"\""+data1_nrrd+"\"",
                     ", outputdir="+"\""+outputdir+"\"",
                     ", table_csv="+"\""+table_csv+"\""+"\'"])

    clean_metric_dict = _run_fiji_and_read_table(fiji_cmd, outputdir + "table.csv")
    for idx, (key, value) in enumerate(clean_metric_dict.items()):
        if idx == 0:
            continue
        print(key + ":", value)

    return clean_metric_dict

def Skeletonise(array,voxel_size,fiji_path):

    if not isinstance(array, np.ndarray) or array.dtype != np.uint8:
        print("Error: The input array is not an 8-bit array.")
        return
    
    unique_values = np.unique(array)
    if len(unique_values) != 2 or 0 not in unique_values or 255 not in unique_values:
        print("Error: The input array is not a binary array.")
        return    
    tempdir = tempfile.TemporaryDirectory()
    data1_nrrd = os.path.join(tempdir.name, "img.nrrd")
    table_csv = os.path.join(tempdir.name,"table.csv")
    outputdir = os.path.join(tempdir.name, "outputdir")
    skeleton_tif = os.path.join(tempdir.name, "skeleton.tif")
    macro_file = os.path.abspath(os.path.join(os.path.dirname(__file__),"Macros/Skeletonise_API_Test.py"))
    
    # save to temporary directory
    header = {'units': ['um', 'um', 'um'],'spacings': voxel_size}

    nrrd.write(data1_nrrd,array,header)
    
    
    fiji_cmd = "".join([fiji_path, " --ij2", " --headless", " --run", " "+macro_file, 
                         " \'image="+"\""+data1_nrrd+"\"", 
                         ", skeleton_tif="+"\""+skeleton_tif+"\"",
                         ", outputdir="+"\""+outputdir+"\"",
                         ", table_csv="+"\""+table_csv+"\""+"\'"])

    skeleton_tif = outputdir + "skeleton.tif"
    _run_fiji_and_check(fiji_cmd, skeleton_tif)
    plt.figure()
    skeleton_tif=tiff.imread(skeleton_tif)
    z_center = skeleton_tif.shape[2] // 2
    plt.imshow(skeleton_tif[:, :, z_center])
        
    return skeleton_tif
        

def Analyze_Skeleton(array,voxel_size,fiji_path,pruneCycleMethod=None,pruneEnds=True,excludeRoi=False,calculateShortestPaths=True,verbose=True,displaySkeletons=False):

    if not isinstance(array, np.ndarray) or array.dtype != np.uint8:
        print("Error: The input array is not an 8-bit array.")
        return
    
    unique_values = np.unique(array)
    if len(unique_values) != 2 or 0 not in unique_values or 255 not in unique_values:
        print("Error: The input array is not a binary array.")
        return    
    pruneCycleMethod =str(pruneCycleMethod)
    pruneEnds = str(pruneEnds)
    excludeRoi = str(excludeRoi)
    calculateShortestPaths = str(calculateShortestPaths)
    verbose = str(verbose)
    displaySkeletons = str(displaySkeletons)
    
    tempdir = tempfile.TemporaryDirectory()
    data1_nrrd = os.path.join(tempdir.name,"img.nrrd")
    table_csv = os.path.join(tempdir.name,"table.csv")
    outputdir = os.path.join(tempdir.name,"outputdir")
    skeleton_tif = os.path.join(tempdir.name,"skeleton.tif")
    macro_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "Macros/Analyze_Skeleton_API_Test.py"))
    
    # save to temporary directory
    header = {'units': ['um', 'um', 'um'],'spacings': voxel_size}

    nrrd.write(data1_nrrd,array,header)
    
    fiji_cmd = "".join([fiji_path, " --ij2", " --headless", " --run", " "+macro_file, 
                         " \'image="+"\""+data1_nrrd+"\"",  
                         ", pruneCycleMethod="+"\""+pruneCycleMethod+"\"",
                         ", pruneEnds="+"\""+pruneEnds+"\"",
                         ", excludeRoi="+"\""+excludeRoi+"\"",
                         ", calculateShortestPaths="+"\""+calculateShortestPaths+"\"",
                         ", verbose="+"\""+verbose+"\"",
                         ", displaySkeletons="+"\""+displaySkeletons+"\"",
                         ", skeleton_tif="+"\""+skeleton_tif+"\"",
                         ", outputdir="+"\""+outputdir+"\"",
                         ", table_csv="+"\""+table_csv+"\""+"\'"])

    clean_metric_dict = _run_fiji_and_read_table(fiji_cmd, outputdir + "table.csv")
    for idx, (key, value) in enumerate(clean_metric_dict.items()):
        if idx == 0:
            continue
        print(key + ":", value)

    if displaySkeletons=="True":
       skeleton_tif = outputdir +"skeleton.tif"
       skeleton_tif=tiff.imread(skeleton_tif)
       z_center = skeleton_tif.shape[2] // 2
       plt.imshow(skeleton_tif[:, :, z_center]);plt.show()

    return clean_metric_dict, skeleton_tif

def Intertrabecular_Angles(array,voxel_size,fiji_path,minimumValence=3,maximumValence=50,marginCutOff=10,minimumTrabecularLength=0,useClusters=False,iteratePruning=False,printCentroids=False,printCulledEdgePercentages=False,showSkeleton=False):

    if not isinstance(array, np.ndarray) or array.dtype != np.uint8:
        print("Error: The input array is not an 8-bit array.")
        return
    
    unique_values = np.unique(array)
    if len(unique_values) != 2 or 0 not in unique_values or 255 not in unique_values:
        print("Error: The input array is not a binary array.")
        return    
    minimumValence = str(minimumValence)
    maximumValence = str(maximumValence)
    marginCutOff = str(marginCutOff)
    minimumTrabecularLength =str(minimumTrabecularLength)
    iteratePruning = str(iteratePruning)
    printCentroids = str(printCentroids)
    printCulledEdgePercentages = str(printCulledEdgePercentages)
    useClusters = str(useClusters)
    showSkeleton = str(showSkeleton)
    
    tempdir = tempfile.TemporaryDirectory()
    data1_nrrd = os.path.join(tempdir.name,"img.nrrd")
    skeleton_tif = os.path.join(tempdir.name,"skeleton.tif")
    table_csv = os.path.join(tempdir.name,"table.csv")
    outputdir = os.path.join(tempdir.name, "outputdir")
    macro_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "Macros/Inter_Trabecular_Angles_API_Test.py"))
    
    # save to temporary directory
    header = {'units': ['um', 'um', 'um'],'spacings': voxel_size}

    nrrd.write(data1_nrrd,array,header)

    fiji_cmd = "".join([fiji_path, " --ij2", " --headless", " --run", " "+macro_file, 
                         " \'image="+"\""+data1_nrrd+"\"", ", skeleton_tif="+"\""+skeleton_tif+"\"",
                         ", minimumValence="+"\""+minimumValence+"\"",", marginCutOff="+"\""+marginCutOff+"\"",
                         ", minimumTrabecularLength="+"\""+minimumTrabecularLength+"\"",
                         ", maximumValence="+"\""+maximumValence+"\"",
                         ", useClusters="+"\""+useClusters+"\"",
                         ", iteratePruning="+"\""+iteratePruning+"\"",", printCentroids="+"\""+printCentroids+"\"",
                         ", printCulledEdgePercentages="+"\""+printCulledEdgePercentages+"\"",
                         ", showSkeleton="+"\""+showSkeleton+"\"",
                         ", outputdir="+"\""+outputdir+"\"",
                         ", skeleton_tif="+"\""+skeleton_tif+"\"",
                         ", table_csv="+"\""+table_csv+"\""+"\'"])
    
    clean_metric_dict = _run_fiji_and_read_table(fiji_cmd, outputdir + "table.csv")
    for idx, (key, value) in enumerate(clean_metric_dict.items()):
        if idx == 0:
            continue
        print(key + ":", value)
    return clean_metric_dict


if __name__ == "__main__":
    filepath = "/BoneJ_Headless-main/ROIs/emu.nrrd"
    array,array1header = nrrd.read(filepath)
    voxel_size = [25,25,25] #microns 
    fiji_path = "~/Fiji.app/ImageJ-linux64"
    Fractal_Dimension_Results = Fractal_Dimension(array,voxel_size,fiji_path,startBoxSize=48,smallestBoxSize=6,scaleFactor=1.2,autoParam=True)
    Surface_Area_Result= Surface_Area(array,voxel_size,fiji_path)
    Analzye_Skeleton_Result = Analyze_Skeleton(array,voxel_size,fiji_path,pruneCycleMethod=None,pruneEnds=True,excludeRoi=False,calculateShortestPaths=True,verbose=True,displaySkeletons=True)
    Intertrabecular_Angles_Result = Intertrabecular_Angles(array,voxel_size,fiji_path,minimumValence=3,maximumValence=50,marginCutOff=10,minimumTrabecularLength=0,iteratePruning=False,printCentroids=False,useClusters=False,printCulledEdgePercentages=False)
    Skeletonise_Result=Skeletonise(array,voxel_size,fiji_path)
    
       
        
        
        
    


    
   

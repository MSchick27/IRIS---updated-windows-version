"""
Frontend GUI Script for the Global Analysis Tool
This script constructs the Graphical User Interface (GUI) and links buttons and options to corresponding functions, which, in turn, interface with the pyTRIR_globalanalysis.py script.
The structure is similar to other frontends, with the exception that different widgets and plots are generated.
"""
import sys
import numpy as np
from time import strftime,sleep
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg,NavigationToolbar2QT
from matplotlib import cm
import matplotlib.colors as colors
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
from matplotlib.colorbar import Colorbar

import pandas as pd
from itertools import zip_longest

from PyQt6 import QtCore, QtGui, QtWidgets,uic

#own packages
from IRpackages.TRIR import pyTRIR_pack,pyTRIR_bgcorr,pyTRIR_globalanalysis,TRIRwidgets


class TRIR_glotar():
    def initer(instance):
        try:
            global jsondataset
            jsondataset = TRIRwidgets.getjsonfile()
        except:
            print('no data imported so far...')

        print('building Global module with instance as self variable')
        '''this part is added to build the plotting canvas inside the ui'''
        #Frame for the canvas
        instance.glotarcanvasframe = instance.findChild(QtWidgets.QFrame,'globalcanvas')
        if 'CheckerGlotar' in locals() or 'CheckerGlotar' in globals():
            print("no need to regenerate canvas")
        else:
            print("building canvas")
            global CheckerGlotar
            CheckerGlotar=1
            instance.horizontalglotarLayout= QtWidgets.QVBoxLayout(instance.glotarcanvasframe)
            instance.horizontalglotarLayout.setObjectName('canvas_glotar_layout')
            #the canvas
            instance.glotarfig = plt.figure(11,figsize=(10, 10))
            plt.rc('font', size=10) #controls default text size
            plt.rcParams['xtick.major.pad']='1'
            plt.rcParams['ytick.major.pad']='1'

            instance.grid = instance.glotarfig.add_gridspec(11, 11, hspace=0.01, wspace=0.01,bottom=0.09,top=0.95,left=0.05,right=0.95)
            instance.data_ax = instance.glotarfig.add_subplot(instance.grid[0:3, 0:3])
            instance.data_ax.set_xlabel('time [ps]',labelpad=.1)
            instance.data_ax.set_title('raw',pad=.1)

            instance.chisquared_ax = instance.glotarfig.add_subplot(instance.grid[0:3, 8:11])
            instance.chisquared_ax.set_title('CHi Squared',pad=.1)
            instance.chisquared_ax.set_xlabel('iterations',labelpad=.1)
            instance.chisquared_ax.set_ylabel('X',labelpad=.1)

            instance.kvalues_ax = instance.glotarfig.add_subplot(instance.grid[4:7, 8:11])
            instance.kvalues_ax.set_xlabel('iterations',labelpad=.1)
            instance.kvalues_ax.set_ylabel('kvalues',labelpad=.1)

            instance.svd_ax = instance.glotarfig.add_subplot(instance.grid[4:7, 0:3],sharey=instance.data_ax,sharex=instance.data_ax)
            instance.svd_ax.set_title('svd',pad=.1)

            instance.singular_values_ax = instance.glotarfig.add_subplot(instance.grid[8:11, 0:3])
            instance.singular_values_ax.set_title('singular values',pad=.1)
            instance.singular_values_ax.set_xlabel('scans',labelpad=.1)
            instance.singular_values_ax.set_yscale('log')

            instance.singular_spektra_ax = instance.glotarfig.add_subplot(instance.grid[8:11, 8:11])
            instance.singular_spektra_ax.set_title('singular values spectra',pad=.1)
            instance.singular_spektra_ax.set_xlabel('pixels',labelpad=.1)

            instance.FIT_ax = instance.glotarfig.add_subplot(instance.grid[0:3, 4:7])
            instance.FIT_ax.set_title('std deviation',pad=.1)
            instance.FIT_ax.set_xlabel('scans',labelpad=.1)
            instance.FIT_ax.set_ylabel('pixels',labelpad=.1)

            instance.S_ax = instance.glotarfig.add_subplot(instance.grid[4:7, 4:7])
            instance.S_ax.set_title('S-Komponents',pad=.1)
            instance.S_ax.set_xlabel('pixels',labelpad=.1)
            instance.S_ax.set_ylabel('OD',labelpad=.1)

            instance.C_ax = instance.glotarfig.add_subplot(instance.grid[8:11, 4:7])
            instance.C_ax.set_title('Concentration Profiles',pad=.1)
            instance.C_ax.set_xlabel('pixels',labelpad=.1)
            instance.C_ax.set_ylabel('OD',labelpad=.1)

            instance.glotarcanvas = FigureCanvasQTAgg(instance.glotarfig) 
            instance.glotartoolbar= NavigationToolbar2QT(instance.glotarcanvas,instance.glotarcanvasframe)

            instance.horizontalglotarLayout.addWidget(instance.glotarcanvas)
            instance.horizontalglotarLayout.addWidget(instance.glotartoolbar)
            

            instance.speciesnumber = instance.findChild(QtWidgets.QLineEdit,'speciesedit')
            instance.species_t0 = instance.findChild(QtWidgets.QLineEdit,'y0edit')
            instance.zeroedit = instance.findChild(QtWidgets.QLineEdit,'zeroedit')
            instance.setbutton = instance.findChild(QtWidgets.QPushButton,'setbutton')
            instance.setbutton.clicked.connect(lambda:TRIR_glotar.SetupMODELwidget(instance))
            #modelwidget
            instance.ModelTable = instance.findChild(QtWidgets.QTableWidget,'modelwidget')
            #instance.ModelTable.setSizeAdjustPolicy(QtWidgets.QAbstractScrollArea.AdjustToContents)
            instance.ModelTable.resizeColumnsToContents()
            instance.pixelslice = instance.findChild(QtWidgets.QLineEdit,'pixelsliceedit')
            instance.delayslice = instance.findChild(QtWidgets.QLineEdit,'delaysliceedit')

            instance.startglob = instance.findChild(QtWidgets.QPushButton,'analyse_3')
            instance.startglob.clicked.connect(lambda:TRIR_glotar.GLOBAL_analysis_start(instance))

            instance.export_results = instance.findChild(QtWidgets.QPushButton,'exportresults')
            instance.export_results.clicked.connect(lambda: TRIR_glotar.export_resultsplots(instance))

            instance.importstyle = instance.findChild(QtWidgets.QComboBox,'importstyle')
            


    def SetupMODELwidget(instance):
        """Function to setup Tabwidget to generate models

                    Args:
                        instance    (class instance):   GUI instance keeps button objects and textedit available
                    Returns:

                    Description:
                        Setupfunction to update the model in the Tabwidget when transient speciesnumber gets changed
        """
        instance.headers = ['A','B','C','D','E','F','G','H','I','J','K','L','M']
        speciesnumber = int(instance.speciesnumber.text())
        print(f'updated Model to {speciesnumber} species')
        instance.ModelTable.setColumnCount(speciesnumber)
        instance.ModelTable.setRowCount(speciesnumber)
        instance.ModelTable.resizeColumnsToContents()
        instance.ModelTable.setHorizontalHeaderLabels(instance.headers)

        examplemodel = np.zeros(shape=(speciesnumber,speciesnumber))
        if speciesnumber >= 2:
            examplemodel[0,1] = 1
            if speciesnumber >= 3:
                examplemodel[1,2] = 0.1
                if speciesnumber >= 4:
                    examplemodel[2,3] = 0.01
        
        for i in range(speciesnumber):
            for j in range(speciesnumber):
                instance.ModelTable.setItem(i,j,QtWidgets.QTableWidgetItem(str(examplemodel[i,j])))

    
    def slicestr_to_list(datlist, slicestring):
        slicelist = slicestring.split(':')
        slice1,slice2 = slicelist[0],slicelist[1]
        if slice1 == '':
            slice1 = 0
        if slice2 == '':
            slice2 = len(datlist)
        print('slices from Strings:',slice1,slice2)
        datlist = datlist[int(slice1):int(slice2)]
        return datlist,int(slice1),int(slice2)

    def delayslice_to_list(datlist,slicestring):
        slicelist = slicestring.split(':')
        slice1, slice2 = str(slicelist[0]), str(slicelist[1])
        if slice1 == '':
            slice1 = 0
        if slice2 == '':
            slice2 = datlist[-1]
        print('Delay times:', slice1, slice2)
        def closest_index(lst, target):
            return min(range(len(lst)), key=lambda i: abs(lst[i] - target))
        sl1,sl2 = closest_index(datlist,float(slice1)),closest_index(datlist,float(slice2))
        print('slices from Strings:', sl1, sl2)
        datlist = datlist[int(sl1):int(sl2)+1]
        print(datlist)
        return datlist, int(sl1), int(sl2)+1

    def GLOBAL_analysis_start(instance):
        """Function to start the globalanalysis script

                Args:
                    instance    (class instance):   GUI instance keeps button objects and textedit available
                Returns:

                Description:
                    Connected to the analyse button to start the globalanalysis fitting process. There is no return
                    since the results are saved in a fit_result dict and saved as a class instance to be called from
                    other functions.
        """
        wavenumbers = jsondataset['wn']
        sliced_wn,pixelslice1,pixelslice2 = TRIR_glotar.slicestr_to_list(wavenumbers,str(instance.pixelslice.text()))
        delays = jsondataset['delays']
        sliced_delays,delayslice1,delayslice2 = TRIR_glotar.delayslice_to_list(delays,str(instance.delayslice.text()))
        databgsub = pyTRIR_pack.modify_arrays.subtract_bg(jsondataset)
        if str(instance.importstyle.currentText())== "use background":
            databgsub = jsondataset['bgdata']
        data = databgsub[pixelslice1:pixelslice2,delayslice1:delayslice2]
        print(np.shape(data))



        speciesnumber = instance.ModelTable.rowCount()
        model = np.zeros(shape=(speciesnumber,speciesnumber))
        for row in range(speciesnumber):
            for col in range(speciesnumber):
                item = instance.ModelTable.item(row,col)
                if item == None:
                    item =0
                model[row,col]= float(item.text())

        print(model)
        y0list = str(instance.species_t0.text()).split(',')
        y0_model = [int(item) for item in y0list]
        modelstobezero = str(instance.zeroedit.text()).split(',')

        global globalanalys
        globalanalys = pyTRIR_globalanalysis.Globalanalysis()
        instance.analysis_results =  globalanalys.startglobalanalysis(model,y0_model,data,sliced_delays,sliced_wn,modelstobezero=modelstobezero)

        TRIR_glotar.plotanalysis(instance)

    def export_resultsplots(instance):
        statestring = 'ABCDEFGHIJKLMNOP'

        kinetic_Dict = dict()
        kinetic_Dict['delays'] = instance.analysis_results['delays']
        kinetic_Dict['wavenumbers'] = instance.analysis_results['wavenumbers']
        kinetic_Dict['singular values'] = instance.analysis_results['singular values']

        for i,species in enumerate(np.transpose(instance.analysis_results['C'])):
            kinetic_Dict[str('C-profile-'+ str(statestring[i]))] = species
        for i,DAS in enumerate(instance.analysis_results['S']):
            kinetic_Dict[str('DAS-'+ str(statestring[i]))] = DAS

        kinetic_Dict['DATA'] = instance.analysis_results['data'].reshape(-1)
        kinetic_Dict['SVD'] = instance.analysis_results['reconstructed data'].reshape(-1)
        kinetic_Dict['FIT'] = instance.analysis_results['fit data'].reshape(-1)

        delays_data_shaped = list()
        wavenumbers_data_shaped = list()
        for i in range(len(kinetic_Dict['delays'])):
            for j in range(len(kinetic_Dict['wavenumbers'])):
                delays_data_shaped.append(kinetic_Dict['delays'][i])
                wavenumbers_data_shaped.append(kinetic_Dict['wavenumbers'][j])

        kinetic_Dict['delays shaped'] = delays_data_shaped
        kinetic_Dict['wavenumbers shaped'] = wavenumbers_data_shaped

        keys = list(kinetic_Dict.keys())
        values = list(kinetic_Dict.values())
        rows = list(zip_longest(*values, fillvalue=pd.NA))
        df = pd.DataFrame(rows, columns=keys)
        print(df.head(40))
        file_name, _ = QtWidgets.QFileDialog.getSaveFileName(instance, "Save File", "",
                                                             "Text Files (*.csv)")
        df.to_csv(str(file_name), index=False)
        print('file successfully save to:', str(file_name))




    def clearglotarcanva(instance):
        instance.data_ax.cla()
        instance.chisquared_ax.cla()
        instance.kvalues_ax.cla()
        instance.singular_values_ax.cla()
        instance.singular_spektra_ax.cla()
        instance.svd_ax.cla()
        instance.FIT_ax.cla()
        instance.S_ax.cla()
        instance.C_ax.cla()
        globalanalys.kparameter = list()
        globalanalys.objectivetracking = list()

    def plotanalysis(instance):
        """Plotting script for GUI

            Args:
                instance    (class instance):   GUI instance includes fit_result dict
            Returns:

            Description:
                 Plotting scripts for canvas. Generally the plotting scripts clear the canva via
                 clear...canva function and replot everything.
        """
        TRIR_glotar.clearglotarcanva(instance)
        statestring = 'ABCDEFGHIJKLMNOP'

        instance.data_ax.imshow(np.transpose(instance.analysis_results['data']), cmap='RdBu_r', aspect='auto', origin='lower',vmin=-1*np.max(np.abs(instance.analysis_results['data'])),vmax=1*np.max(np.abs(instance.analysis_results['data'])))
        
        instance.chisquared_ax.set_title('residues')
        chisdata = instance.analysis_results['chi squared']
        instance.chisquared_ax.plot(np.arange(len(chisdata)),chisdata,color='#d62728',label=str(f'{chisdata[-1]:.3g}'))#red
        instance.chisquared_ax.set_yscale('log')
        instance.chisquared_ax.legend()

        knumber = len(instance.analysis_results['k parameters'][0,:])
        iterations = len(instance.analysis_results['k parameters'][:,0])
        for i in range(knumber):
            ktimes = [(1/item) for item in instance.analysis_results['k parameters'][:,i]]
            instance.kvalues_ax.plot(np.arange(iterations),ktimes,label= f'{i}:{ktimes[-1]:.4g}')
        instance.kvalues_ax.legend()    


        instance.singular_values_ax.set_title('singular Values')
        instance.singular_values_ax.plot(np.arange(len(instance.analysis_results['singular values'])),instance.analysis_results['singular values'],marker='o',color='#9467bd')
        instance.singular_values_ax.set_yscale('log')
        instance.singular_values_ax.grid(True)


        for v in instance.analysis_results['v vectors']:
            instance.singular_spektra_ax.plot(instance.analysis_results['wavenumbers'],v)

        instance.svd_ax.imshow(np.transpose(instance.analysis_results['reconstructed data']), cmap='RdBu_r', aspect='auto', origin='lower',vmin=-1*np.max(np.abs(instance.analysis_results['data'])),vmax=1*np.max(np.abs(instance.analysis_results['data'])))


        instance.FIT_ax.imshow(np.transpose(instance.analysis_results['fit data']), cmap='RdBu_r', aspect='auto', origin='lower',vmin=-1*np.max(np.abs(instance.analysis_results['fit data'])),vmax=1*np.max(np.abs(instance.analysis_results['fit data'])))
        instance.FIT_ax.set_title('Fit')
        i = 0
        for signal in instance.analysis_results['S']:
            instance.S_ax.plot(instance.analysis_results['wavenumbers'],signal,label=str(statestring[i]))
            i= i+1
        instance.S_ax.legend()
        instance.S_ax.set_title('Delay Ass. Spectra (DAS)')
        
        i=0
        for state in np.transpose(instance.analysis_results['C']):
            instance.C_ax.plot(instance.analysis_results['delays'],state,label=str(statestring[i]))
            i=i+1
        instance.C_ax.set_xscale('log')
        instance.C_ax.legend()
        instance.C_ax.set_title('Concentration Profiles')
        
        instance.glotarcanvas.draw()



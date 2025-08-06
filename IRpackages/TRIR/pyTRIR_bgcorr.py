"""
Separate Python script for background correction of TRIR spectra.

Function: TRIRbgcorr is called to initiate the fitting process and utilizes other supporting functions.

meanofslicedelays: In general, data slices selected by the user from late-time signals along the time axis are averaged.
If the user does not specify any slices, only the last delay is used without averaging.

CUT1d: Based on the pixel slice provided by the user, only the pixel values that should be included in the background
correction are extracted from the data.

fitspec: The extracted data points for the delays are then fitted using an n-th degree polynomial fit (Polyfit), which is
retained as the background spectrum.

fitbgtoTRIR: This function takes the background spectrum and scales it with an offset and a scaling factor to fit the
remaining data points of the TRIR spectrum using scipy.optimize.
"""


import numpy as np

import matplotlib.pyplot as plt
from typing import Iterable
from scipy import optimize as opt


def meanofsliceddelays(d2array,slices):
    if slices == ':':
            new_arr = d2array[:,-1]
    else:
        new_arr_list = []
        slices = slices.split(',')
        for slice in slices:
            slice = slice.split(':')
            arrpart = d2array[:,int(slice[0]):int(slice[1])]
            new_arr_list.append(arrpart)

        
        print(np.shape(new_arr_list)) 
        newslicedarray = np.concatenate(new_arr_list,axis=1)
        print(np.shape(newslicedarray))      
        new_arr = np.mean(newslicedarray,axis=1)
    
    print('Spektrum to fit: ' +str(np.shape(new_arr)))

    return new_arr


def cut1d(listofslices,arr):
            if listofslices == ':':
                new_arr = arr
            else:
                new_arr_list = []
                listofslices = listofslices.split(',')
                for slice in listofslices:
                    slice = slice.split(':')
                    arrpart = arr[int(slice[0]):int(slice[1])]
                    for value in arrpart:
                        new_arr_list.append(value)
                
                new_arr = np.array(new_arr_list)
                

            return new_arr

def fitspec(x,y,polynomialdeg,pixelslice,weights):
    """ 
    fits a polynomial to the x,y data given to the function
    for fitting the data is reduced to the pixels you want to fit via the slices
    additionally weights are used for polyfit
    """
    fitpixelsx=cut1d(pixelslice,x)
    fitpixelsy=cut1d(pixelslice,y)
    weights = cut1d(pixelslice,weights)
    polypar = np.polyfit(fitpixelsx,fitpixelsy,polynomialdeg,w=weights)
    polyfunk = np.poly1d(polypar)
    polyfity = polyfunk(x)
    polyfitx = x
    return polyfitx,polyfity,polyfunk






def fitbgtoTRIR(d2dataarray,wavenumbers:Iterable[float],d1delays:Iterable[float],pixelslice:str,polyfitfunction):
    """Fitting Funktion to generate a background for a TRIR spectrum

            Args:
                d2dataarray     (2d-array):     data array containing the values of the TRIR spectrum in shape=(wavenumbers,delays)
                wavenumbers     (iterable):     list/array of wavenumbers for pixels
                d1delays        (iterable):     list/array of delaytimes
                pixelslice      (str):          string with slices for pixels to take into account (example= 0:7,12:15)
                                                Different Pixelregions must be seperated with a comma
                polyfitfunction (np.poly1d object): Polyfitfunktion from fitting process before
            Returns:
                d2bgarray       (2d-array):     background spectrum in same shape as d2dataarray
                bgparameters    (2d-array):     shape=(4,delays) containing parameter of fit and errors
                                                Fitfunktion a + b*x     [a,a_error,b,b_error]
            Description:                                                                                -
                Funtion to fit the Backgroundspectrum to all delays via offset and factor
                Fit function therefore looks like:  = a + b * B(lambda)
                a:offset
                b:factor
                B(lambda) backgroundfit to selected delays in the TRIR data

                For each delay, the parameters a and b are adjusted to achieve an effective background correction. The
                parameters are stored along with their respective errors and displayed in the GUI, allowing users to assess
                the quality of the background correction. Additionally, this information can provide insights into the
                kinetics of the background signals.
    """
    wavenumberscropped = cut1d(pixelslice,wavenumbers)

    def varyfunc(wavenumberscropped,a,b):
        return a + b * polyfitfunction(wavenumberscropped)


    d2bgarray = np.zeros(np.shape(d2dataarray))
    bgparameters = np.zeros((4,len(d1delays)))
    for index,delaytime in enumerate(d1delays):
        spectrumatdelay = d2dataarray[:,index]
        fitpixelsatdelay = cut1d(pixelslice,spectrumatdelay)
        
        guess = [0.001,0.001]
        par,cov = opt.curve_fit(varyfunc,wavenumberscropped,fitpixelsatdelay,maxfev=10000,p0=guess)
        par_errors = np.diag(cov)
        bgparameters[0,index] = par[0]
        bgparameters[1,index] = par_errors[0]
        bgparameters[2,index] = par[1]
        bgparameters[3,index] = par_errors[1]

        data = varyfunc(wavenumbers,*par)
        d2bgarray[:,index] = data

    return d2bgarray,bgparameters




#starting the fitting process
def TRIRbgcorr(jsondataset:dict,polynomial:int,avgdelayslice:str,pixelslice:str):
    """MAIN FUNCTION called by the widget GUI script to start the bg correction

                Args:
                    jsondataset     (dict):     backend dict containing data entries for delays wavenumbers std data etc. of a TRIR spectrum
                    polynomial      (int):      value of polynomial degree to fit the chosen delay/s
                    avgdelayslice   (str):      slice string to select delays to generate Background spectrum
                                                ':' just takes the last delay
                                                if values given (example='40:44') the script will automatically calculate the mean of the delays 40-44
                                                ! Attention can not use '-2:' to take the last 2 delays, limited translation methods of slice strings to actual slices
                    pixelslice      (str):      String with slices for pixels to take into account (example= 0:7,12:15)
                                                ! Different Pixelregions must be seperated with a comma
                Returns:

                Description:                                                                                -
                    The Backend of the FTIR module works like a big dict where the data for each file is saved
                    under the filename key. Each key of data hold another dict where information like x and y
                    data, individual settings, backgrounds and button-values are saved.
                    The plot function then iterates the keys and eventually plots the individual datasets.
        """
    print('i will calculate the TRIR bg correction')
    latest_data = jsondataset['data']
    print('check:'+str(np.shape(latest_data)))
    noisesforfit =np.mean((jsondataset['noise']),axis=1)
    noisesforfit = noisesforfit[-1]
    weightsforfit = [(1/item ) for item in noisesforfit]
    

    
    xdata = jsondataset['wn']
    ydata = meanofsliceddelays(latest_data,avgdelayslice)
    polyfitx,polyfity,polyfunk = fitspec(xdata,ydata,polynomial,pixelslice,weightsforfit)
    
    bgarraydata,bgparamterarray = fitbgtoTRIR(latest_data,jsondataset['wn'],jsondataset['delays'],pixelslice,polyfunk)
    print('check:'+str(np.shape(bgarraydata)))

    return bgarraydata,xdata,ydata,polyfitx,polyfity,bgparamterarray



import numpy as np
import scipy as sc
import matplotlib.pyplot as plt
import lmfit
#from scipy.optimize import minimize


class Globalanalysis():
    kparameter= list()
    objectivetracking= list()
    Sng=np.array([])
    reconstructed_data=np.array([] )
    U_vectors=np.array([])
    V_vectors=np.array([])
    wavenumbers=list()
    analysis_results = dict()

        
    def startglobalanalysis(self,model,y0_model,data,delays,wavenumbers,modelstobezero=[]):
        '''Function to calculate globalanalysis foir a given dataset and target model

        inputs:
            model           nparray     path to model saved as csv or txt
                                        model has format    0,1,0
                                                            0,0,0.1
                                                            0,0,0 symmetric matrix A->B and B->C with initial k values
            y0_model        list        list of transient species to give information which exists in the beginning
                                        example [1,0,0] -> only species A exists in the beginning
            data                        nparray     spectral data
            delays          list           list of delay times
            wavenumbers     list        of wavenumbers in the data
            modelstobezero  list of str list of models where the spectral response should be zero
                                    example ['S_2','S_3']
        -----------------------------
        returns:

        '''
        data = np.transpose(data)
        self.wavenumbers = wavenumbers
        timepoints = delays
        print('datashape:',np.shape(data),'timpoints:',np.shape(timepoints),'wn',np.shape(wavenumbers))
        #MODELStobeZERO=['S_2','S_3']#,'S_0']
        self.Sng,self.reconstructed_data,self.U_vectors,self.V_vectors = Globalanalysis.SVD_spectra(data,int(np.shape(model)[0]))
        parameters = Globalanalysis.generate_kinetic_model_parameters(self,model)
        params = lmfit.Parameters()
        for key in parameters:
            if 'k' in key:
                params.add(key,value=parameters[key]['value'],min=0,vary=parameters[key]['vary'])
            if 'S' in key:
                if any(elem in key for elem in modelstobezero):
                    print('models fixed zero spectra:',key)
                    params.add(key,value=0,vary=False)
                else:
                    print('models variable spectra:', key)
                    params.add(key,value=parameters[key]['value'],vary=parameters[key]['vary'])


        Globalanalysis.FIT(self,data,y0_model,timepoints,params,model)
        i=0
        for key in parameters_forLMFIT_dict:
            if 'k' in key:
                i = i +1
        k_parameternumber = i
        self.kparametermatrix = np.reshape(self.kparameter,newshape=(len(self.kparameter)//k_parameternumber,k_parameternumber))
        print(f'finished after iterations:{np.shape(self.kparametermatrix)[0]}')


        #generate data
        self.analysis_results['data'] = data
        self.analysis_results['wavenumbers'] = wavenumbers
        self.analysis_results['delays'] = delays
        self.analysis_results['reconstructed data'] = self.reconstructed_data
        self.analysis_results['v vectors'] = self.V_vectors
        self.analysis_results['u vectors'] = self.U_vectors
        self.analysis_results['singular values'] = self.Sng
        self.analysis_results['C'] = C
        self.analysis_results['S'] = S
        self.analysis_results['fit data'] =  Globalanalysis.calculate_synthetic_data(C,S)
        self.analysis_results['chi squared'] =  self.objectivetracking
        self.analysis_results['k parameters'] =  self.kparametermatrix      #type [[],[],[]]
        self.analysis_results['parameters'] = result.params
        print(self.analysis_results['parameters'])


        return self.analysis_results

    

    def calculate_synthetic_data(C_matrix,S_matrix):
        AC = np.dot(C_matrix,S_matrix)
        return AC

    def residue_DATA_FIT(A_matrix_data,AC_fitmatrix):
        #Calculate residue of DATA(A) and FITDATA(AC)
        DIFF = np.subtract(A_matrix_data,AC_fitmatrix)
        #residue = np.linalg.norm(DIFF)**2
        residue = DIFF
        return residue

    def calculate_DAS(self,A, C,parameters_forLMFIT):
        def objective_function(S_flat, A, C):
            """
            Objective function to minimize ||A - C*S||^2.
            """
            S = S_flat.reshape(C.shape[1], A.shape[1])  # Reshape the flattened S to its original shape
            return np.linalg.norm(A - np.dot(C, S))**2

        S = Globalanalysis.translate_sparamatrix(self,parameters_forLMFIT)
        return S

    def SVD_spectra(data,num_components_to_keep):
        """
    Function to calculate the Singular Value Decomposition of a spectra 
     returns 
        -S-Matrix to plot the Singular Values and show their priority #plt.semilogy(S, marker='o', linestyle='-')
        -reconstructed data in same format as input data restricted to the num of components
        -U_vectors 
        -V-Vectors
    example:
    S,rdata,Uv,Vv = SVD_spectra(array[:,:],3)
    """
        U, S, V = np.linalg.svd(data, full_matrices=False)
        reconstructed_data = np.dot(U[:, :num_components_to_keep], np.dot(np.diag(S[:num_components_to_keep]), V[:num_components_to_keep, :]))
        U_vec = []
        V_vec = []
        for i in range(num_components_to_keep):
            U_vec.append(U[:,i])
            V_vec.append(V[i,:])

        return S,reconstructed_data,U_vec,V_vec



    def translate_sparamatrix(self,parameters_forLMFIT):
        S = np.zeros_like(self.V_vectors)
        for i in range(len(S[:,0])):
            for j in range(len(S[0,:])):
                value = parameters_forLMFIT[str('S_'+str(i)+str(j))]#['value']
                S[i,j] = value
        return S






    def generate_kinetic_model_parameters(self,model_matrix):
        """
    function to generate paramters for concentration profiles
    takes modelmatrix and generates the parameters needed to describe the physical model

    MODELmatrix must be square !
    -------------------------------
    returns:
        dictionary with all parameters:
            'k_ij' -> kinetic rates parameters
            example k_AB describes rate for A -> B
            
            'S_ij' -> Decay Associated Spectra parameters

    """
        # Check if the model matrix is square
        if np.shape(model_matrix)[0] != np.shape(model_matrix)[1]:
            raise ValueError("Model matrix must be square.")

        print('Model with shape:',np.shape(model_matrix))
        statenumber = int(np.shape(model_matrix)[0])
    
        #generate prameters for fitting and functions
        parameters_forLMFIT = dict()
        statestring = 'ABCDEFGHIJKLMNOP'
        for i in range(statenumber):
            for j in range(statenumber):
                if model_matrix[i,j] != 0:
                    parameters_forLMFIT[str('k_'+str(statestring[i])+str(statestring[j]))]= {'value': model_matrix[i,j],'min':0,'vary':True}
    
        for i in range(statenumber):
            for j in range(len(self.wavenumbers)):
                    parameters_forLMFIT[str('S_'+str(i)+str(j))]= {'value': 0,'vary':True}

    
        print('####PARAMETERS GENERATED:')
        print(parameters_forLMFIT)
        return parameters_forLMFIT


    def kinetic_derivatives(y,t,params_LMFIT,model_matrix):
        """
        This function takes in model and parameters to generate all needed ODEs which need to be solved
        for the transient species kinetics

        Args:
        MODEL MATRIX    (2d array):     must be square for the global analysis to run
                                        example: for a reaction like A -> B -> C
                                          A B C
                                        A 0 1 0
                                        B 0 0 0.1
                                        C 0 0 0
        params_LMFIT      (lmfit parameters):
    --------------------------
    returns list of dertivatives for the individual States eg. [dA,dB,...,dN] 
        following derivatives should result
        dA = -k_AB * y[0]
        dB = -k_BC * y[1] + k_AB * y[0]
        dC =  k_BC * y[1]
    """
        statenumber= np.shape(model_matrix)[0]
        statestring = 'ABCDEFGHIJKLMNOP'
        derivative_list= []
    
        for i in range(statenumber):
            derivative = 0
            for j in range(statenumber):
                if model_matrix[i,j]!=0:
                    derivative = derivative - params_LMFIT[str('k_'+str(statestring[i])+str(statestring[j]))] * y[i]
                if model_matrix[j,i]!=0:
                    derivative = derivative + params_LMFIT[str('k_'+str(statestring[j])+str(statestring[i]))] * y[j]

            derivative_list.append(derivative)

        return derivative_list

    def generate_Concentration_Profiles(t,y0,parameters_forLMFIT,model_matrix):
        """ 
        function to integrate differential equations:

        Args:
            t   (iterable)            of timepoints, (delays)
            y0  (list)                concentrations at timepoint t=0, [A0,B0,...,N0] mostly [1,0,...,0]
            parameters_forLMfit:      Parameteter object of lmfit model
            model_matrix:             square matrix describing the model
    -----------------------------
    returns:
        list of concentrations profiles [A0,B0,C0
                                         A1,B1,C2
                                         An,Bn,Cn]
    """
        y = sc.integrate.odeint(Globalanalysis.kinetic_derivatives,y0,t,args=(parameters_forLMFIT,model_matrix))
        return y





    def OBJECTIVE_FIT(parameters_forLMFIT,self,A_matrix_data,y0,t,model_matrix):
        """
        Objective-FIT-function to be minimized.

        Description:
            First taking in the modelmatrix and fit parameters as well as the species at t0, Concentration profiles
            are generated 'C' with shape=(delays,species). After that the Delay Associated spectras are calculated
            'S' shape=(species,pixels). The synthetic data is calculated with matrixmultiplication of C and S. The
            residue of Fit and real data is calculated and residue and k parameters of this iteration are appended
            to a tracking list for later analysis.

            The script like this ensures a stepwise parameter fitting of k parameters and S-paramters and a fast
            minimization.
        """
        global C , S
        C = Globalanalysis.generate_Concentration_Profiles(t,y0,parameters_forLMFIT,model_matrix)
        S = Globalanalysis.calculate_DAS(self,A_matrix_data,C,parameters_forLMFIT)
        AC = Globalanalysis.calculate_synthetic_data(C,S)
        residue = Globalanalysis.residue_DATA_FIT(A_matrix_data,AC)
        self.objectivetracking.append(np.linalg.norm(residue)**2)

        global parameters_forLMFIT_dict
        parameters_forLMFIT_dict =parameters_forLMFIT.valuesdict()
        for key in parameters_forLMFIT_dict:
            if 'k' in key:
                self.kparameter.append(parameters_forLMFIT_dict[key])

        return residue


    def FIT(self,data,y0,t,parameters_forLMFIT,model_matrix):
        """Basic FIT script

            Args:
                data    (2d array):     data array in shape=(delays,wavenumbers)
                y0      (list):         list of integers to define transient species existing at t=0
                t       (iterable):     timepoints from data
                parameters_forLMFIT:    After all parameters are generated, they are needed for the
                                        lmfit.Minimizer funktion
                model_matrix    (2d array):
            Returns:

            Description:
                MAin Fitfunction to bind the Objective Funktion to be minimized to the lmfit module.
                """
        global result
        mini = lmfit.Minimizer(Globalanalysis.OBJECTIVE_FIT,params=parameters_forLMFIT,fcn_args=(self,data,y0,t,model_matrix))
        result = mini.minimize(max_nfev=3000)
        report = lmfit.report_fit(result,show_correl=False)
        print(report)








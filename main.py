import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import math
import time


# Definição das classes a serem utilizadas

class Concreto:
    def __init__(self,fck):
        self.fck=fck  #Megapascal
        self.e_cu= None #Por mil
        self.e_c2= None #Por mil
        self.n= None
        self.sigma_cd= None #Megapascal
        self.E_s= None #Megapascal

    def fp_c(self):  #Fisical Properties of concrete
        if self.fck<=50:
            self.e_c2=2
            self.e_cu=3.5
            self.n=2
        else:
            self.e_c2=(2+0.085*(self.fck-50)**0.53)
            self.e_cu=(2.6+35*((90-self.fck)/100)**4)
            self.n=1.4+23.4*(((90-self.fck)/100)**4)

    def re_c(self,gamma_c):  #Rusch effect
        if self.fck<=40:
            self.sigma_cd=0.85*self.fck/gamma_c
        else:
            self.sigma_cd=0.85*self.fck*((40/self.fck)**(1/3))/gamma_c

    def ss_c(self,deformation):  #stress strain curve of concrete
        if deformation<0:
                sigma=0
        if (0<=deformation) and (deformation<=self.e_c2):
            sigma=self.sigma_cd*(1-(1-(deformation/self.e_c2))**(self.n))
        if deformation>self.e_c2:
            sigma=self.sigma_cd
        return sigma
    
    def ds_c(self,deformation):  #derivative of stress strain curve
        if deformation<0:
            sigma=0
        if (0<=deformation) and (deformation<=self.e_c2):
            sigma=self.sigma_cd*(self.n/self.e_c2)*((1-(deformation/self.e_c2))**(self.n - 1))
        if deformation>self.e_c2:
            sigma=0
        return sigma

class Aço:
    def __init__(self,fyk,E_s,diametro):
        self.fyk=10*fyk #Megapascal
        self.fyd = None#Megapascal
        self.E_s=E_s #Megapascal
        self.e_yd = None#Por mil
        self.diametro =None # em mm

    def f_p(self,gamma_s):  #Fisical Properties of steel
        self.fyd=self.fyk/gamma_s
        self.e_yd=1000*self.fyd/self.E_s

    def ss_s(self,deformation):  #stress strain curve of steel
        if (abs(deformation)>=0) and (abs(deformation)<=self.e_yd):
            sigma=self.fyd*deformation/(self.e_yd)
        if  abs(deformation)>=self.e_yd:
            sigma=self.fyd*deformation/abs(deformation)
        return sigma
            
    def ds_s(self,deformation):  #derivative of stress strain curve of steel
        if (abs(deformation)>=0) and (abs(deformation)<=self.e_yd):
            sigma=self.E_s/(1000)
        if  abs(deformation)>=self.e_yd:
            sigma=0
        return sigma
    
    def Area(self, diametro):
        if isinstance(diametro, list):  # Verifica se é uma lista
            self.diametro = [(d**2) * 0.25 * np.pi * (1/1000) * (1/1000) for d in diametro]
        else:  # Se não for uma lista, assume que é um único valor
            resultado = (diametro**2) * 0.25 * np.pi * (1/1000) * (1/1000)
            self.diametro = [resultado]  # Cria uma lista com um único valor

class Geometria:
    def __init__(self):
        self.b = None
        self.h= None
        self.Area= None
        self.Xcg= None
        self.Ycg= None
        self.Sx= None
        self.Sy= None
        self.Ixx= None
        self.Iyy= None
        self.Ixy= None
        self.pontos_c=None
        self.pontos_s= None

    def properties(self,pontos):
        ai=0
        self.Area=0
        self.Sx=0
        self.Sy=0
        self.Ixx=0
        self.Iyy=0
        self.Ixy=0
        self.h=max(pontos.iloc[:,2])-min(pontos.iloc[:,2])    #se lembrar que uma tabela no python começa no 0
        self.b=max(pontos.iloc[:,1])-min(pontos.iloc[:,1])
        self.pontos_c=0
        self.pontos_s=0
        for i in range(0,pontos.shape[0]-1):
            ai=pontos.iat[i,1]*pontos.iat[i+1,2]-pontos.iat[i+1,1]*pontos.iat[i,2]
            self.Area=self.Area+ai
            self.Sx=self.Sx+ai*(pontos.iat[i,2]+pontos.iat[i+1,2])
            self.Sy=self.Sy+ai*(pontos.iat[i,1]+pontos.iat[i+1,1])
            self.Iyy=self.Iyy+ai*(pontos.iat[i,1]**2 + pontos.iat[i,1]*pontos.iat[i+1,1] + pontos.iat[i+1,1]**2)
            self.Ixx=self.Ixx+ai*(pontos.iat[i,2]**2 + pontos.iat[i,2]*pontos.iat[i+1,2] + pontos.iat[i+1,2]**2)
            self.Ixy=self.Ixy+ai*(pontos.iat[i,1]*pontos.iat[i+1,2] + 2*(pontos.iat[i,1]*pontos.iat[i,2] + pontos.iat[i+1,1]*pontos.iat[i+1,2]) + pontos.iat[i,2]*pontos.iat[i+1,1])
        if self.Area>0:
                self.Area=self.Area/2
                self.Sx=self.Sx/6
                self.Sy=self.Sy/6
                self.Ixx=self.Ixx/12
                self.Iyy=self.Iyy/12
                self.Ixy=self.Ixy/24
        else:
                self.Area=-self.Area/2
                self.Sx=-self.Sx/6
                self.Sy=-self.Sy/6
                self.Ixx=-self.Ixx/12
                self.Iyy=-self.Iyy/12
                self.Ixy=-self.Ixy/24
        self.Xcg=self.Sy/self.Area
        self.Ycg=self.Sx/self.Area

    def translation(self,pontos):
        for i in range(0,pontos.shape[0]):
            pontos.iat[i,0]=pontos.iat[i,0]
            pontos.iat[i,1]=pontos.iat[i,1]-self.Xcg
            pontos.iat[i,2]=pontos.iat[i,2]-self.Ycg
        return pontos

    def pontos_secao(self,pontos_c,pontos_s):  # Corrigido para estar no nível certo
        self.pontos_c=pontos_c
        self.pontos_s=pontos_s

    def rotacao(self,pontos,theta): #theta cresce no antihorário
        pontos2=pontos
        for i in range(0,pontos.shape[0]):
            x=pontos.iat[i,1]
            y=pontos.iat[i,2]
            pontos2.iat[i,1]=x*math.cos(theta)+y*math.sin(theta)
            pontos2.iat[i,2]=-x*math.sin(theta)+y*math.cos(theta)
        return pontos2
    
## Definição das funções a serem utilizadas no cálculo do concreto

def pot_J_barra(concreto,m,e):
    n=concreto.n
    c=concreto.e_c2
    pot_const=((e**(m+1))/(m+1))
    if e<0:
        return 0
    
    produtorio = np.prod([(c/(n + j)) for j in range(1, m + 2)])
    pot = pot_const - math.factorial(m)*produtorio

    if e <= c:
        sum=0
        for i in range(1, m + 2):
            sum += ((-1)**(i-1))*((c-e)**(n+i))*(math.comb(m,i-1))/((n+i)*(c)**(n-m+i-1))
        pot = pot + sum

    return pot*concreto.sigma_cd   #Multiplica por sigma_cd para colocar a dimensão do valor

def pot_I_barra(concreto,m,e): #para m a partir de 1 (que nem nos slides)
    n=concreto.n
    c=concreto.e_c2
    if e < 0:
        return 0

    # Constante inicial
    Im_val = (e**m) / math.factorial(m)
    
    for i in range(1, m + 1):
        produtorio = np.prod([(n + j) for j in range(1, i + 1)])  # Produto dos termos (n + j)
        Im_val += ((-c)**i * e**(m - i)) / (math.factorial(m - i) * produtorio)
    if e <= c:
        # Adicionar o termo final quando 0 <= e <= c
        produtorio = np.prod([(n + j) for j in range(1, m + 1)])  # Produto dos termos (n + j)
        Im_val += ((-1)**(m + 1) * c**(-n) * (c - e)**(n + m)) / produtorio

    return Im_val*concreto.sigma_cd

def pot_K_barra(concreto,e):  # veio da integral por partes
    pot=pot_I_barra(concreto,2,e)*e-pot_I_barra(concreto,3,e)
    return pot

def f_mi(m,concreto,deformacoes,ponto_1,ponto_2,tolerancia):

    x1=ponto_1[0]
    y1=ponto_1[1]
    x2=ponto_2[0]
    y2=ponto_2[1]
    epsilon0=deformacoes[0]
    kx=deformacoes[1]
    ky=deformacoes[2]
    #Cálculo de variáveis a serem utilizadas
    e_1=epsilon0+ky*x1-kx*y1
    e_2=epsilon0+ky*x2-kx*y2
    dif_e=e_2-e_1
    gi=ponto_1[1]*e_2-ponto_2[1]*e_1
    hi=x1*e_2-x2*e_1
    #Diferenças em x e y
    delta_x=ponto_2[0]-ponto_1[0]
    delta_y=ponto_2[1]-ponto_1[1]
    #diferenças nos potenciais I_barra
    deltaI1=pot_I_barra(concreto,1,e_2)-pot_I_barra(concreto,1,e_1)
    deltaI2=pot_I_barra(concreto,2,e_2)-pot_I_barra(concreto,2,e_1)
    deltaI3=pot_I_barra(concreto,3,e_2)-pot_I_barra(concreto,3,e_1)
    #diferenças nos potenciais J_barra
    deltaJ1=pot_J_barra(concreto,1,e_2)-pot_J_barra(concreto,1,e_1)
    deltaJ2=pot_J_barra(concreto,2,e_2)-pot_J_barra(concreto,2,e_1)
    #diferenças nos potenciais K_barra
    deltaK=pot_K_barra(concreto,e_2)-pot_K_barra(concreto,e_1)

    if abs(dif_e)<tolerancia[4]:
        e=(e_1+e_2)*0.5  #deformação média entre os vértices
        match m:
            case 1:
                return pot_I_barra(concreto,1,e)
            case 2:
                return pot_I_barra(concreto,1,e)*(y1+y2)*0.5
            case 3:
                return (pot_I_barra(concreto,2,e)/deformacoes[1]) + pot_I_barra(concreto,1,e)*(y1+y2)*0.5
            case 4:
                return pot_I_barra(concreto,1,e)*(x1+x2)*0.5
            case 5:
                return pot_I_barra(concreto,1,e)*(x1+x2)*0.5 - (pot_I_barra(concreto,2,e)/deformacoes[2]) 
            case 6:
                return concreto.ss_c(e)
            case 7:
                return concreto.ss_c(e)*(y1+y2)*0.5
            case 8:
                return concreto.ss_c(e)*(x1+x2)*0.5
            case 9:
                return concreto.ss_c(e)*(y1**2 + y2*y1 + y2**2)*(1/3)
            case 10:
                return concreto.ss_c(e)*(x1*y2 + 2*(x1*y1 + x2*y2) + x2*y1)*(1/6)
            case 11:
                return concreto.ss_c(e)*(x1**2 + x2*x1 + x2**2)*(1/3)
    else:
        match m:
            case 1:
                return deltaI2/dif_e
            case 2:
                return (gi*deltaI2+delta_y*deltaK)/(dif_e**2)
            case 3:
                return deltaI3/(kx*dif_e) + (gi*deltaI2+delta_y*deltaK)/(dif_e**2)
            case 4:
                return (hi*deltaI2+delta_x*deltaK)/(dif_e**2)
            case 5:
                return (hi*deltaI2+delta_x*deltaK)/(dif_e**2) - deltaI3/(ky*dif_e) 
            case 6:
                return deltaI1/dif_e
            case 7:
                return (gi*deltaI1+delta_y*deltaJ1)/(dif_e**2)
            case 8:
                return (hi*deltaI1+delta_x*deltaJ1)/(dif_e**2)
            case 9:
                return (deltaI1*gi**2 + 2*gi*delta_y*deltaJ1 + deltaJ2*delta_y**2)/(dif_e**3)
            case 10:
                return (deltaI1*gi*hi + (gi*delta_x + hi*delta_y)*deltaJ1 + deltaJ2*delta_y*delta_x)/(dif_e**3)
            case 11:
                return (deltaI1*hi**2 + 2*hi*delta_x*deltaJ1 + deltaJ2*delta_x**2)/(dif_e**3)

def esf_res_c(concreto,pontos,deformacoes,tolerancia):
    N_c=0
    Mx_c=0
    My_c=0
    epsilon0=deformacoes[0]
    kx=deformacoes[1]
    ky=deformacoes[2]

    for i in range(0,pontos.pontos_c.shape[0]-1):
        dif_x=pontos.pontos_c.iat[i+1,1]-pontos.pontos_c.iat[i,1]
        dif_y=pontos.pontos_c.iat[i+1,2]-pontos.pontos_c.iat[i,2] 
        ponto_1=[pontos.pontos_c.iat[i,1],pontos.pontos_c.iat[i,2]]
        ponto_2=[pontos.pontos_c.iat[i+1,1],pontos.pontos_c.iat[i+1,2]]
        if abs(kx*pontos.h)>tolerancia[3]:
            N_c = N_c  + dif_x*f_mi(1,concreto,deformacoes,ponto_1,ponto_2,tolerancia)/kx
            Mx_c= Mx_c - dif_x*f_mi(3,concreto,deformacoes,ponto_1,ponto_2,tolerancia)/kx
            My_c= My_c + dif_x*f_mi(4,concreto,deformacoes,ponto_1,ponto_2,tolerancia)/kx
        else:
            if abs(kx*pontos.h)<tolerancia[3] and abs(ky*pontos.h)>tolerancia[3]:
                N_c = N_c  + dif_y*f_mi(1,concreto,deformacoes,ponto_1,ponto_2,tolerancia)/ky
                Mx_c= Mx_c - dif_y*f_mi(2,concreto,deformacoes,ponto_1,ponto_2,tolerancia)/ky
                My_c= My_c + dif_y*f_mi(5,concreto,deformacoes,ponto_1,ponto_2,tolerancia)/ky
            else:
                if abs(kx*pontos.h)<tolerancia[3] and abs(ky*pontos.h)<tolerancia[3]:
                    N_c = concreto.ss_c(epsilon0)*pontos.Area
                    Mx_c = concreto.ss_c(epsilon0)*pontos.Sx
                    My_c = concreto.ss_c(epsilon0)*pontos.Sy
    
    return [N_c,Mx_c,My_c]

def jac_res_c(concreto,pontos,deformacoes,tolerancia):

    j_c = np.zeros((3,3)) #criação da matriz jacobiana
    [N_c,Mx_c,My_c] = esf_res_c(concreto,pontos,deformacoes,tolerancia)
    epsilon0=deformacoes[0]
    kx=deformacoes[1]
    ky=deformacoes[2]

    for i in range(0,pontos.pontos_c.shape[0]-1):
        dif_x=pontos.pontos_c.iat[i+1,1]-pontos.pontos_c.iat[i,1]
        dif_y=pontos.pontos_c.iat[i+1,2]-pontos.pontos_c.iat[i,2] 
        ponto_1=[pontos.pontos_c.iat[i,1],pontos.pontos_c.iat[i,2]]
        ponto_2=[pontos.pontos_c.iat[i+1,1],pontos.pontos_c.iat[i+1,2]]
        if abs(kx*pontos.h)>tolerancia[3]:
            j_c[0,0] = j_c[0,0] - dif_x*f_mi(6,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[1,1] = j_c[1,1] - dif_x*f_mi(9,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[2,2] = j_c[2,2] - dif_x*f_mi(11,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[0,1] = j_c[0,1] + dif_x*f_mi(7,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[0,2] = j_c[0,2] - dif_x*f_mi(8,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[1,2] = j_c[1,2] + dif_x*f_mi(10,concreto,deformacoes,ponto_1,ponto_2,tolerancia)

        if abs(kx*pontos.h)<tolerancia[3] and abs(ky*pontos.h)>tolerancia[3]:
            j_c[0,0] = j_c[0,0] - dif_y*f_mi(6,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[1,1] = j_c[1,1] - dif_y*f_mi(9,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[2,2] = j_c[2,2] - dif_y*f_mi(11,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[0,1] = j_c[0,1] + dif_y*f_mi(7,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[0,2] = j_c[0,2] - dif_y*f_mi(8,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            j_c[1,2] = j_c[1,2] + dif_y*f_mi(10,concreto,deformacoes,ponto_1,ponto_2,tolerancia)
            
        if abs(kx*pontos.h)<tolerancia[3] and abs(ky*pontos.h)<tolerancia[3]:
            j_c[0,0]=-concreto.ds_c(epsilon0)*pontos.Area
            j_c[0,1]=-concreto.ds_c(epsilon0)*pontos.Sx
            j_c[1,0]=j_c[0,1]
            j_c[0,2]=-concreto.ds_c(epsilon0)*pontos.Sy                                                            
            j_c[2,0]=j_c[0,2]
            j_c[1,2]=concreto.ds_c(epsilon0)*pontos.Ixy                   
            j_c[2,1]=j_c[1,2]
            j_c[1,1]=-concreto.ds_c(epsilon0)*pontos.Ixx
            j_c[2,2]=-concreto.ds_c(epsilon0)*pontos.Iyy                    

            return j_c
        
    if abs(kx*pontos.h)>tolerancia[3]:
            
        j_c[1,1]=j_c[1,1] + 2*Mx_c
        j_c[0,1]=j_c[0,1] + N_c
        j_c[1,2]=j_c[1,2] + My_c
        j_c[1,0]=j_c[0,1]
        j_c[2,1]=j_c[1,2]
        j_c[2,0]=j_c[0,2]

        return j_c/kx
    
    if abs(kx*pontos.h)<tolerancia[3] and abs(ky*pontos.h)>tolerancia[3]:

        j_c[2,2]=j_c[2,2] + 2*My_c
        j_c[0,2]=j_c[0,2] + N_c
        j_c[1,2]=j_c[1,2] + Mx_c
        j_c[1,0]=j_c[0,1]
        j_c[2,1]=j_c[1,2]
        j_c[2,0]=j_c[0,2]

        return j_c/ky


### Definição das funções a serem utilizadas no cálculo do aço

def esf_res_s(aco,pontos,deformacoes):
    N_s=0
    Mx_s=0
    My_s=0
    epsilon0=deformacoes[0]
    kx=deformacoes[1]
    ky=deformacoes[2]

    for i in range(0,pontos.shape[0]):
        e=epsilon0+pontos.iloc[i,1]*ky-pontos.iloc[i,2]*kx
        N_s = N_s + aco.ss_s(e)*pontos.iloc[i,3]
        Mx_s = Mx_s - aco.ss_s(e)*pontos.iloc[i,3]*pontos.iloc[i,2]
        My_s = My_s + aco.ss_s(e)*pontos.iloc[i,3]*pontos.iloc[i,1]
    
    return [N_s,Mx_s,My_s]

def jac_res_s(aco,pontos,deformacoes):
    j_s = np.zeros((3,3)) #criação da matriz jacobiana
    epsilon0=deformacoes[0]
    kx=deformacoes[1]
    ky=deformacoes[2]

    for i in range(0,pontos.shape[0]):
        e=epsilon0+pontos.iloc[i,1]*ky-pontos.iloc[i,2]*kx
        j_s[0,0]=j_s[0,0]-aco.ds_s(e)*pontos.iloc[i,3]
        j_s[1,0]=j_s[1,0]+aco.ds_s(e)*pontos.iloc[i,3]*pontos.iloc[i,2]
        j_s[0,1]=j_s[1,0]
        j_s[1,1]=j_s[1,1]-aco.ds_s(e)*pontos.iloc[i,3]*(pontos.iloc[i,2]**2)
        j_s[2,0]=j_s[2,0]-aco.ds_s(e)*pontos.iloc[i,3]*pontos.iloc[i,1]
        j_s[0,2]=j_s[2,0] 
        j_s[2,1]=j_s[2,1]+aco.ds_s(e)*pontos.iloc[i,3]*pontos.iloc[i,1]*pontos.iloc[i,2]
        j_s[1,2]=j_s[2,1]
        j_s[2,2]=j_s[2,2]-aco.ds_s(e)*pontos.iloc[i,3]*(pontos.iloc[i,1]**2)        
    return j_s

#### Método de Newton Raphson

def f_admensional(resistente,solicitante,concreto,pontos):
    # Normal
    f1=((solicitante[0]-resistente[0])/(concreto.sigma_cd*pontos.Area))**2
    f2=((solicitante[1]-resistente[1])/(concreto.sigma_cd*pontos.Area*pontos.h))**2
    f3=((solicitante[2]-resistente[2])/(concreto.sigma_cd*pontos.Area*pontos.h))**2
    return np.sqrt(f1 + f2 + f3)

def j_admensional(j,concreto,pontos):
    detj=np.linalg.det(j)
    dividendo=(concreto.sigma_cd**3)*pontos.Area*((pontos.Ixx + pontos.Iyy)**2)
    return detj/dividendo

def newton_raphson(concreto,aco,pontos,def_inicial,solicitante,tolerancia):
    epsilon0=def_inicial[0]
    kx=def_inicial[1]
    ky=def_inicial[2]
    deformacoes=np.array([epsilon0,kx,ky])
    Sol=[]
    #Cálculo dos esforços no concreto e no aço
    [N_c,Mx_c,My_c] = esf_res_c(concreto,pontos,deformacoes,tolerancia)
    [N_s,Mx_s,My_s] = esf_res_s(aco,pontos.pontos_s,deformacoes)
    [Nr, Mrx, Mry] = np.array([N_c, Mx_c, My_c]) + np.array([N_s, Mx_s, My_s])
    resistente = [Nr,Mrx,Mry]
    #Cálculo da norma admensionalizada:
    f_ad=f_admensional(resistente,solicitante,concreto,pontos)
    if abs(f_ad)<=tolerancia[1]:
        print("Chute inicial já serve como solução para o par de deformações")
        return
    else:
        #Cálculo da matriz jacobiana com as deformações iniciais:
        j_s=jac_res_s(aco,pontos.pontos_s,deformacoes)
        j_c=jac_res_c(concreto,pontos,deformacoes,tolerancia)
        j = j_c + j_s
        if abs(np.linalg.det(j)) < tolerancia[2]:
            print("Matriz singular, não existe solução")  
            return 
        else:
            i=1
            Sol.append([i, f_ad, epsilon0,kx,ky, Nr, Mrx, Mry])
            #Loop com as interações
            while (abs(f_ad)>= tolerancia[1] ) and (i <= tolerancia[0])  :
                #Resolução do sistema de equações
                x = np.linalg.solve(j,(solicitante-resistente))
                # Atualização das deformações
                deformacoes = deformacoes - x
                #Cálculo dos novos esforços e jacobianos
                [N_c,Mx_c,My_c] = esf_res_c(concreto,pontos,deformacoes,tolerancia)
                [N_s,Mx_s,My_s] = esf_res_s(aco,pontos.pontos_s,deformacoes)
                [Nr, Mrx, Mry] = np.array([N_c, Mx_c, My_c]) + np.array([N_s, Mx_s, My_s])
                resistente = [Nr,Mrx,Mry]
                j_s=jac_res_s(aco,pontos.pontos_s,deformacoes)
                j_c=jac_res_c(concreto,pontos,deformacoes,tolerancia)
                j = j_c + j_s      
                #Cálculo do determinante para a matriz adimensionalizada
                j_ad = j_admensional(j,concreto,pontos)
                if abs(j_ad) < tolerancia[2]:
                    print("Matriz singular, não existe solução ")  
                    return 
                else:
                    f_ad=f_admensional(resistente,solicitante,concreto,pontos)
                    i=i+1
                    Sol.append([i, f_ad, deformacoes[0], deformacoes[1], deformacoes[2], Nr, Mrx, Mry])
            return Sol







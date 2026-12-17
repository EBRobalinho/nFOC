import numpy as np
import pandas as pd
from main import *
import time
from multiprocessing import Pool

# Início do processo
inicio = time.perf_counter()

def ad(concreto,aco,pontos,solicitante):
    nu=(solicitante[0])/(concreto.sigma_cd*pontos.Area)
    mux=(solicitante[1])/(concreto.sigma_cd*pontos.Area*pontos.h)
    muy=(solicitante[2])/(concreto.sigma_cd*pontos.Area*pontos.b)  #confirmar se não deve-se considerar no local h como braço
    omega = sum(aco.diametro)*aco.fyd/(concreto.sigma_cd*pontos.Area)
    return [nu,mux,muy,omega]

def flecha_ad(flecha_inicial,prop_secoes):
    x=prop_secoes.iloc[-1,1]
    y=prop_secoes.iloc[-1,2]
    f1=(x-flecha_inicial[0])**2
    f2=(y-flecha_inicial[1])**2
    return [np.sqrt((f1+f2)),x,y]

def verificacao_dif_finitas_ad(m,concreto,aco,L,pontos,flecha_inicial,solicitante,tolerancia):
    #Definição dos vetores que armazenarão as variáveis
    prop_secoes=pd.DataFrame({'Seção':[],'x':[],'y':[],'curvatura_x':[],'curvatura_y':[],'Normal':[],'Momento_x':[],'Momento_y':[]})
    #Cálculo do comprimento finito do pilar
    delta_L=L/m
    iterator=0
    solicitante0=solicitante
    f_ad=1
    while f_ad>tolerancia[5]*L:
        #Considerações a respeito do cálculo das deformações iniciais na secao da base do pilar
        def_inicial=[0,0,0]
        res=newton_raphson(concreto,aco,pontos,def_inicial,solicitante,tolerancia)
            # Verifica se o DataFrame não está vazio
        if res:
            # Pega a última linha
            ultima_linha = res[-1]
            # Extrai os valores de "epsilon_0", "kx" e "ky"
            deformacoes = [ultima_linha[2], ultima_linha[3], ultima_linha[4]]
            epsilon_0=deformacoes[0]
            kx=deformacoes[1]
            ky=deformacoes[2]
            seccao={"Seção":0,  #Cálculo das propriedades da seção da base
                    'x':(ky/1000)*(delta_L**2)*0.5,
                    'y':(-kx/1000)*(delta_L**2)*0.5,
                    'curvatura_x':(kx),
                    'curvatura_y':(ky),
                    'Normal':solicitante0[0],
                    'Momento_x':solicitante0[1]+ solicitante0[0]*(-flecha_inicial[1]+ (-kx/1000)*(delta_L**2)*0.5),
                    'Momento_y':solicitante0[2]+ solicitante0[0]*(flecha_inicial[0]- (ky/1000)*(delta_L**2)*0.5)
                    }
            prop_secoes=pd.concat([prop_secoes, pd.DataFrame([seccao])], ignore_index=True)
            for j in range(1,m):
                i=j+m*iterator
                res=newton_raphson(concreto,aco,pontos,def_inicial,np.array([prop_secoes.iloc[-1,5],prop_secoes.iloc[-1,6],prop_secoes.iloc[-1,7]]),tolerancia)  #Caso n funcione buscar oss esforços assim, usar o método que fiz acima
                if res:
                    # Pega a última linha
                    ultima_linha = res[-1]
                    # Extrai os valores de "epsilon_0", "kx" e "ky"
                    deformacoes = [ultima_linha[2], ultima_linha[3], ultima_linha[4]]
                    epsilon_0=deformacoes[0]
                    kx=deformacoes[1]
                    ky=deformacoes[2]
                    if i==(1+m*iterator):
                        seccao={"Seção":i,  #Cálculo das propriedades da seção da base
                        'x':(ky*(delta_L**2)/1000 + 2*prop_secoes.iloc[i-1,1]),
                        'y':(-kx*(delta_L**2)/1000 + 2*prop_secoes.iloc[i-1,2]),
                        'curvatura_x':(kx),
                        'curvatura_y':(ky),
                        'Normal':solicitante0[0],
                        'Momento_x':solicitante0[1]+ solicitante0[0]*(-flecha_inicial[1]+ (-kx*(delta_L**2)/1000 + 2*prop_secoes.iloc[i-1,2])),
                        'Momento_y':solicitante0[2]+ solicitante0[0]*( flecha_inicial[0]- (ky*(delta_L**2)/1000 + 2*prop_secoes.iloc[i-1,1]))
                        }
                        prop_secoes=pd.concat([prop_secoes, pd.DataFrame([seccao])], ignore_index=True)
                    else:
                        seccao={"Seção":i,  #Cálculo das propriedades da seção da base
                        'x':(ky*(delta_L**2)/1000 + 2*prop_secoes.iloc[i-1,1] - prop_secoes.iloc[i-2,1]),
                        'y':(-kx*(delta_L**2)/1000 + 2*prop_secoes.iloc[i-1,2] - prop_secoes.iloc[i-2,2]),
                        'curvatura_x':(kx),
                        'curvatura_y':(ky),
                        'Normal':solicitante0[0],
                        'Momento_x':solicitante0[1]+ solicitante0[0]*( -flecha_inicial[1]+ (-kx*(delta_L**2)/1000 + 2*prop_secoes.iloc[i-1,2] - prop_secoes.iloc[i-2,2])),
                        'Momento_y':solicitante0[2]+ solicitante0[0]*( flecha_inicial[0]- (ky*(delta_L**2)/1000 + 2*prop_secoes.iloc[i-1,1] - prop_secoes.iloc[i-2,1]))
                        }
                        prop_secoes=pd.concat([prop_secoes, pd.DataFrame([seccao])], ignore_index=True)
                else:
                    # Caso o DataFrame esteja vazio
                    print("A seção não aguenta as solicitações (aqui 1).")
                    return prop_secoes
        else:
            # Caso o DataFrame esteja vazio
            print("A seção não aguenta as solicitações (aqui 2).")
            return prop_secoes
        f_ad=flecha_ad(flecha_inicial,prop_secoes)[0]
        flecha_inicial=[flecha_ad(flecha_inicial,prop_secoes)[1],flecha_ad(flecha_inicial,prop_secoes)[2]]
        iterator+=1
        solicitante=solicitante0+np.array([0,-prop_secoes.iloc[-1,5]*flecha_inicial[1],prop_secoes.iloc[-1,5]*flecha_inicial[0]])
    return prop_secoes

# Fim do processo
fim = time.perf_counter()

# Calculando o tempo de execução
tempo_execucao = fim - inicio
print(f"Tempo de execução: {tempo_execucao:.6f} segundos")

